"""FastAPI service powering TracePD's Fintech Web Application & Cloud Run REST API."""

from __future__ import annotations

import base64
import io
import json
import os
import wave
from functools import lru_cache
from pathlib import Path
from typing import Annotated, Any, Literal
from uuid import uuid4

from dotenv import dotenv_values
from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from tracepd.chat.assistant import (
    LANGUAGE_NAMES,
    SupportedLanguage,
    answer_customer_question,
    select_next_suggestions,
)
from tracepd.ingest.loader import (
    parse_bank_feed_csv,
    synthesize_custom_applicant_evidence,
)
from tracepd.pd_model.scorecard import compute_monthly_emi
from tracepd.pii.scrubber import scrub_text
from tracepd.pipeline import (
    TracePDPipeline,
    resolve_repo_root,
    verify_and_save_gemini_key,
)
from tracepd.schemas import (
    ApplicationFeatures,
    BankTransaction,
    CreditOfficerView,
    CustomerView,
    DecisionOutcome,
)
from tracepd.views.i18n import localize_customer_view

REPO_ROOT = resolve_repo_root()
ENV_PATH = REPO_ROOT / ".env"
WEB_DIR = Path(__file__).resolve().parents[1] / "ui" / "web"
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB hard cap


@lru_cache(maxsize=1)
def get_pipeline() -> TracePDPipeline:
    return TracePDPipeline(REPO_ROOT)


def _configured_env_api_key() -> str | None:
    if ENV_PATH.exists():
        cfg = dotenv_values(ENV_PATH)
        file_val = (cfg.get("GEMINI_API_KEY") or "").strip()
        if file_val and file_val != "your_gemini_api_key_here":
            return file_val
    # Support Cloud Run / container env injection (`--set-env-vars GEMINI_API_KEY=AIza...`)
    runtime_val = os.getenv("GEMINI_API_KEY", "").strip()
    if runtime_val.startswith("AIza") or (
        os.getenv("TRACEPD_ENV") == "production"
        and runtime_val
        and runtime_val != "your_gemini_api_key_here"
    ):
        return runtime_val
    return None


app = FastAPI(
    title="TracePD Credit Risk Co-Pilot",
    version="0.3.0",
    description=(
        "Evidence-first credit risk co-pilot combining PII-masked Gemini document extraction, "
        "calibrated WOE Logistic Regression PD, and deterministic policy & What-If guidance."
    ),
)


class DualAssessmentResponse(BaseModel):
    officer_view: CreditOfficerView
    customer_view: CustomerView


class RichWorkbenchResponse(BaseModel):
    """Full interactive state for the dual-persona TracePD web application."""

    applicant_display_label: str = "Applicant"
    application: ApplicationFeatures
    officer_view: CreditOfficerView
    customer_view: CustomerView
    english_customer_view: CustomerView | None = None
    scrubbed_transactions: list[BankTransaction]
    redacted_payslip_base64: str | None = None
    naive_declared_foir: float | None = None
    undisclosed_monthly_emi_inr: float = 0.0
    engine_mode: Literal["live_gemini", "deterministic_offline"]
    initial_suggested_questions: list[str] = Field(default_factory=list)


class SimulationRequest(BaseModel):
    archetype: str = "prime_borrower"
    requested_loan_amount_inr: float | None = Field(default=None, gt=0)
    requested_tenure_months: int | None = Field(default=None, gt=0)
    declared_existing_emi_inr: float | None = Field(default=None, ge=0)
    age_years: int | None = Field(default=None, ge=18, le=100)
    employment_tenure_months: int | None = Field(default=None, ge=0)
    prior_delinquencies_12m: int | None = Field(default=None, ge=0)
    cleared_obligation_amount_inr: float = Field(default=0.0, ge=0.0)
    language: SupportedLanguage = "en"
    prefer_live_gemini: bool = True


class GeminiKeySaveRequest(BaseModel):
    api_key: str = Field(..., min_length=5)


class CustomerChatRequest(BaseModel):
    customer_view: CustomerView
    question: str = Field(..., min_length=1, max_length=1000)
    asked_questions: list[str] = Field(default_factory=list)
    language: SupportedLanguage = "en"
    customer_offer_note: str | None = None
    prefer_live_gemini: bool = True


class CustomerChatResponse(BaseModel):
    application_id: str
    reply: str
    suggested_questions: list[str] = Field(default_factory=list)


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=1200)
    language: SupportedLanguage = "en"


class LocalizeViewRequest(BaseModel):
    english_customer_view: CustomerView
    outcome: DecisionOutcome
    language: SupportedLanguage = "en"


class LocalizeViewResponse(BaseModel):
    customer_view: CustomerView
    suggested_questions: list[str]


@app.post("/api/localize-customer", response_model=LocalizeViewResponse)
def localize_existing_customer_view(req: LocalizeViewRequest) -> LocalizeViewResponse:
    """Instant <1ms localization of an existing CustomerView without re-extracting documents."""
    loc = localize_customer_view(req.english_customer_view, req.outcome, req.language)
    chips = select_next_suggestions(loc, language=req.language, limit=3)
    return LocalizeViewResponse(customer_view=loc, suggested_questions=chips)


def _build_rich_response(
    pipe: TracePDPipeline,
    out: Any,
    *,
    used_live: bool,
    applicant_label: str = "Applicant",
    language: SupportedLanguage = "en",
) -> RichWorkbenchResponse:
    dec = out.officer_view.decision_details
    naive_foir: float | None = None
    undisclosed_emi = 0.0
    if dec.verified_monthly_income_inr and dec.verified_monthly_income_inr > 0:
        annual_rate = float(pipe.policy["affordability"]["benchmark_annual_interest_rate"])
        prop_emi = compute_monthly_emi(
            out.application.requested_loan_amount_inr,
            annual_rate,
            out.application.requested_tenure_months,
        )
        naive_foir = round(
            (out.application.declared_existing_emi_inr + prop_emi)
            / dec.verified_monthly_income_inr,
            4,
        )
        if dec.total_monthly_obligations_inr is not None:
            undisclosed_emi = round(
                max(
                    0.0,
                    dec.total_monthly_obligations_inr - out.application.declared_existing_emi_inr,
                ),
                2,
            )

    b64_img: str | None = None
    if out.redacted_payslip_png_bytes is not None:
        b64_img = base64.b64encode(out.redacted_payslip_png_bytes).decode("ascii")

    localized_cv = localize_customer_view(
        out.customer_view, out.officer_view.outcome, language
    )
    suggestions = select_next_suggestions(localized_cv, language=language, limit=3)

    return RichWorkbenchResponse(
        applicant_display_label=applicant_label,
        application=out.application,
        officer_view=out.officer_view,
        customer_view=localized_cv,
        english_customer_view=out.customer_view,
        scrubbed_transactions=out.scrubbed_transactions,
        redacted_payslip_base64=b64_img,
        naive_declared_foir=naive_foir,
        undisclosed_monthly_emi_inr=undisclosed_emi,
        engine_mode="live_gemini" if used_live else "deterministic_offline",
        initial_suggested_questions=suggestions,
    )


async def _read_bounded_upload(upload: UploadFile, allowed_exts: tuple[str, ...]) -> tuple[bytes, str]:
    filename = upload.filename or f"upload{allowed_exts[0]}"
    if not filename.lower().endswith(allowed_exts):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file '{filename}'; allowed formats: {', '.join(allowed_exts)}.",
        )
    chunk = await upload.read(MAX_UPLOAD_BYTES + 1)
    if len(chunk) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Uploaded file exceeds 10 MB limit.")
    return chunk, filename


@app.get("/health")
def health_check() -> dict[str, Any]:
    pipe = get_pipeline()
    saved_key = _configured_env_api_key()
    return {
        "status": "ok",
        "model_version": pipe.scorecard.model_version,
        "policy_version": pipe.policy.get("policy_version", "1.0.0"),
        "live_gemini_configured": saved_key is not None,
    }


@app.get("/model-card")
def get_model_card() -> dict[str, Any]:
    pipe = get_pipeline()
    card = pipe.load_model_card()
    bin_details: dict[str, Any] = {}
    for feat, spec in pipe.scorecard.binner.specs_.items():
        labels: list[str] = []
        for idx in range(len(spec.woe_values)):
            lo, hi = spec.edges[idx], spec.edges[idx + 1]
            if lo == float("-inf"):
                labels.append(f"≤ {hi:.3g}")
            elif hi == float("inf"):
                labels.append(f"> {lo:.3g}")
            else:
                labels.append(f"{lo:.3g} – {hi:.3g}")
        bin_details[feat] = {
            "bin_labels": labels,
            "counts": spec.bin_counts,
            "bad_rates": spec.bad_rates,
            "woe_values": spec.woe_values,
            "direction": spec.direction,
            "iv": spec.iv,
        }
    card["woe_bin_details"] = bin_details
    return card


@app.get("/demo/borrowers")
def list_demo_borrowers() -> list[dict[str, Any]]:
    pipe = get_pipeline()
    meta = [
        (
            "prime_borrower",
            "Aarav Kulkarni",
            "Prime Borrower",
            "AstraCore Tech · ₹85k/mo",
            "Clean salary match, strong liquidity buffer, zero undisclosed debt.",
        ),
        (
            "hidden_obligations",
            "Rohan Deshmukh",
            "Hidden Obligations",
            "MetroGrid Logistics · ₹60k/mo",
            "0 bureau delinquencies, but recurring NBFC & BNPL auto-debits push FOIR > 50%.",
        ),
        (
            "insufficient_evidence",
            "Meera Nair",
            "Insufficient Evidence",
            "Zenith Retail · Unverified",
            "Camera-blurred payslip & 1-month thin bank feed -> routed to human review.",
        ),
    ]
    out: list[dict[str, Any]] = []
    for arch, person, title, subtitle, desc in meta:
        defaults = pipe.get_demo_application_defaults(arch)
        out.append(
            {
                "archetype": arch,
                "applicant_label": person,
                "title": title,
                "subtitle": subtitle,
                "description": desc,
                "defaults": defaults.model_dump(),
            }
        )
    return out


@app.get("/api/demo/sample-bank-feed")
def download_sample_bank_feed(archetype: str = "hidden_obligations") -> dict[str, Any]:
    pipe = get_pipeline()
    try:
        raw = pipe.get_demo_bank_feed_json(archetype)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    data: dict[str, Any] = json.loads(raw)
    return data


@app.post("/api/settings/gemini-key")
def save_gemini_key(req: GeminiKeySaveRequest) -> dict[str, Any]:
    ok, msg = verify_and_save_gemini_key(req.api_key, ENV_PATH)
    if not ok:
        raise HTTPException(status_code=400, detail=msg)
    return {"status": "saved", "message": msg, "live_gemini_configured": True}


@app.post("/api/apply/fresh", response_model=RichWorkbenchResponse)
async def apply_fresh_loan(
    applicant_name: Annotated[str, Form()] = "New Applicant",
    age_years: Annotated[int, Form()] = 31,
    employment_tenure_months: Annotated[int, Form()] = 24,
    declared_monthly_net_income_inr: Annotated[float, Form()] = 75000.0,
    declared_existing_emi_inr: Annotated[float, Form()] = 5000.0,
    requested_loan_amount_inr: Annotated[float, Form()] = 350000.0,
    requested_tenure_months: Annotated[int, Form()] = 36,
    prior_delinquencies_12m: Annotated[int, Form()] = 0,
    auto_doc_mode: Annotated[Literal["clean", "hidden_emi", "blurry_docs"], Form()] = "clean",
    preset_archetype: Annotated[str, Form()] = "",
    cleared_obligation_amount_inr: Annotated[float, Form()] = 0.0,
    language: Annotated[SupportedLanguage, Form()] = "en",
    payslip_file: Annotated[UploadFile | None, File()] = None,
    bank_feed_file: Annotated[UploadFile | None, File()] = None,
) -> RichWorkbenchResponse:
    """Handle a brand-new loan application (custom uploaded files OR custom generated profile OR demo preset)."""
    pipe = get_pipeline()
    saved_key = _configured_env_api_key()
    use_live = saved_key is not None

    # Case A: User picked a demo preset AND uploaded no custom files
    if preset_archetype and payslip_file is None and bank_feed_file is None:
        out = pipe.assess_demo_borrower(
            preset_archetype,
            prefer_live_gemini=use_live,
            api_key=saved_key,
            application_overrides={
                "age_years": age_years,
                "employment_tenure_months": employment_tenure_months,
                "declared_monthly_net_income_inr": declared_monthly_net_income_inr,
                "declared_existing_emi_inr": declared_existing_emi_inr,
                "requested_loan_amount_inr": requested_loan_amount_inr,
                "requested_tenure_months": requested_tenure_months,
                "prior_delinquencies_12m": prior_delinquencies_12m,
            },
        )
        return _build_rich_response(
            pipe, out, used_live=use_live, applicant_label=applicant_name, language=language
        )

    # Case B: Fresh Custom Application (uses uploaded files if attached, or synthesizes matching docs)
    app_id = f"APP-NEW-{uuid4().hex[:6].upper()}"
    app_payload = {
        "application_id": app_id,
        "age_years": age_years,
        "employment_tenure_months": employment_tenure_months,
        "declared_monthly_net_income_inr": declared_monthly_net_income_inr,
        "declared_existing_emi_inr": declared_existing_emi_inr,
        "requested_loan_amount_inr": requested_loan_amount_inr,
        "requested_tenure_months": requested_tenure_months,
        "prior_delinquencies_12m": prior_delinquencies_12m,
    }

    synth_png, synth_ocr, synth_feed = synthesize_custom_applicant_evidence(
        applicant_name=applicant_name,
        monthly_net_salary_inr=declared_monthly_net_income_inr,
        declared_existing_emi_inr=declared_existing_emi_inr,
        profile_mode=auto_doc_mode,
    )

    ps_bytes = synth_png
    ps_filename = "payslip.png"
    ocr_hint = synth_ocr
    if payslip_file is not None and (payslip_file.filename or "").strip():
        ps_bytes, ps_filename = await _read_bounded_upload(
            payslip_file, (".png", ".jpg", ".jpeg", ".pdf")
        )
        ocr_hint = ""

    feed_payload = synth_feed
    if bank_feed_file is not None and (bank_feed_file.filename or "").strip():
        raw_feed_bytes, feed_name = await _read_bounded_upload(
            bank_feed_file, (".json", ".csv")
        )
        decoded = raw_feed_bytes.decode("utf-8", errors="replace")
        if feed_name.lower().endswith(".csv"):
            feed_payload = parse_bank_feed_csv(decoded)
        else:
            try:
                feed_payload = json.loads(decoded)
            except json.JSONDecodeError as exc:
                raise HTTPException(status_code=400, detail=f"Invalid Bank Feed JSON: {exc}") from exc

    out = pipe.assess_custom_upload(
        application_payload=app_payload,
        bank_feed_payload=feed_payload,
        payslip_bytes=ps_bytes,
        payslip_filename=ps_filename,
        payslip_text_hint=ocr_hint,
        prefer_live_gemini=use_live,
        api_key=saved_key,
        cleared_obligation_amount_inr=cleared_obligation_amount_inr,
    )
    return _build_rich_response(
        pipe,
        out,
        used_live=use_live,
        applicant_label=scrub_text(applicant_name) or "New Applicant",
        language=language,
    )


@app.post("/api/customer/reupload", response_model=RichWorkbenchResponse)
async def customer_reupload_documents(
    application_json: Annotated[str, Form(...)],
    applicant_name: Annotated[str, Form()] = "Applicant",
    language: Annotated[SupportedLanguage, Form()] = "en",
    simulate_clear_docs: Annotated[bool, Form()] = False,
    cleared_obligation_amount_inr: Annotated[float, Form()] = 0.0,
    payslip_file: Annotated[UploadFile | None, File()] = None,
    bank_feed_file: Annotated[UploadFile | None, File()] = None,
) -> RichWorkbenchResponse:
    """Allow a customer in MANUAL_REVIEW / Doc-Request state to re-upload clearer documents."""
    try:
        app_payload = json.loads(application_json)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid application JSON: {exc}") from exc

    pipe = get_pipeline()
    saved_key = _configured_env_api_key()
    use_live = saved_key is not None

    synth_png, synth_ocr, synth_feed = synthesize_custom_applicant_evidence(
        applicant_name=applicant_name,
        monthly_net_salary_inr=float(app_payload.get("declared_monthly_net_income_inr", 50000.0)),
        declared_existing_emi_inr=float(app_payload.get("declared_existing_emi_inr", 0.0)),
        profile_mode="clean",
    )

    if not simulate_clear_docs and payslip_file is None and bank_feed_file is None:
        raise HTTPException(
            status_code=400,
            detail="Please attach a clearer Payslip (PNG/JPG/PDF) or Bank Statement (JSON/CSV).",
        )

    ps_bytes = synth_png
    ps_name = "payslip.png"
    ocr_hint = synth_ocr
    if payslip_file is not None and (payslip_file.filename or "").strip():
        ps_bytes, ps_name = await _read_bounded_upload(
            payslip_file, (".png", ".jpg", ".jpeg", ".pdf")
        )
        ocr_hint = ""

    feed_payload = synth_feed
    if bank_feed_file is not None and (bank_feed_file.filename or "").strip():
        f_bytes, f_name = await _read_bounded_upload(bank_feed_file, (".json", ".csv"))
        txt = f_bytes.decode("utf-8", errors="replace")
        feed_payload = parse_bank_feed_csv(txt) if f_name.lower().endswith(".csv") else json.loads(txt)

    out = pipe.assess_custom_upload(
        application_payload=app_payload,
        bank_feed_payload=feed_payload,
        payslip_bytes=ps_bytes,
        payslip_filename=ps_name,
        payslip_text_hint=ocr_hint,
        prefer_live_gemini=use_live,
        api_key=saved_key,
        cleared_obligation_amount_inr=cleared_obligation_amount_inr,
    )
    return _build_rich_response(
        pipe, out, used_live=use_live, applicant_label=applicant_name, language=language
    )


@app.post("/api/simulate", response_model=RichWorkbenchResponse)
def simulate_scenario(req: SimulationRequest) -> RichWorkbenchResponse:
    """Interactive low-latency simulation endpoint powering live sliders & What-If buttons."""
    pipe = get_pipeline()
    overrides: dict[str, Any] = {}
    for field in (
        "requested_loan_amount_inr",
        "requested_tenure_months",
        "declared_existing_emi_inr",
        "age_years",
        "employment_tenure_months",
        "prior_delinquencies_12m",
    ):
        val = getattr(req, field)
        if val is not None:
            overrides[field] = val

    saved_key = _configured_env_api_key()
    use_live = bool(req.prefer_live_gemini and saved_key)
    try:
        out = pipe.assess_demo_borrower(
            req.archetype,
            prefer_live_gemini=use_live,
            api_key=saved_key,
            application_overrides=overrides or None,
            cleared_obligation_amount_inr=req.cleared_obligation_amount_inr,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return _build_rich_response(pipe, out, used_live=use_live, language=req.language)


@app.post("/assess/demo/{archetype}")
def assess_demo(
    archetype: str,
    role: Annotated[Literal["both", "officer", "customer"], Query()] = "both",
    prefer_live_gemini: Annotated[bool, Query()] = True,
) -> CreditOfficerView | CustomerView | DualAssessmentResponse:
    """Assess one of the 3 canonical demo borrowers with role-scoped payload isolation."""
    saved_key = _configured_env_api_key()
    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    active_key = saved_key or (
        env_key if env_key and env_key != "your_gemini_api_key_here" else None
    )
    try:
        out = get_pipeline().assess_demo_borrower(
            archetype,
            prefer_live_gemini=bool(prefer_live_gemini and active_key),
            api_key=active_key,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    if role == "customer":
        return out.customer_view
    if role == "officer":
        return out.officer_view
    return DualAssessmentResponse(
        officer_view=out.officer_view,
        customer_view=out.customer_view,
    )


@app.post("/assess/upload")
async def assess_upload(
    application_json: Annotated[str, Form(...)],
    bank_feed_json: Annotated[str, Form(...)],
    payslip_file: Annotated[UploadFile | None, File()] = None,
    payslip_text_hint: Annotated[str, Form()] = "",
    cleared_obligation_amount_inr: Annotated[float, Form()] = 0.0,
    role: Annotated[Literal["both", "officer", "customer", "workbench"], Query()] = "both",
    prefer_live_gemini: Annotated[bool, Query()] = True,
) -> CreditOfficerView | CustomerView | DualAssessmentResponse | RichWorkbenchResponse:
    """Assess an uploaded payslip (PDF/PNG/JPG) + bank feed JSON + application features."""
    try:
        app_payload = json.loads(application_json)
        feed_payload = json.loads(bank_feed_json)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid JSON input: {exc}") from exc

    file_bytes: bytes | None = None
    filename = "payslip.png"
    if payslip_file is not None:
        file_bytes, filename = await _read_bounded_upload(
            payslip_file, (".png", ".jpg", ".jpeg", ".pdf")
        )

    pipe = get_pipeline()
    saved_key = _configured_env_api_key()
    use_live = bool(prefer_live_gemini and saved_key)
    out = pipe.assess_custom_upload(
        application_payload=app_payload,
        bank_feed_payload=feed_payload,
        payslip_bytes=file_bytes,
        payslip_filename=filename,
        payslip_text_hint=payslip_text_hint,
        prefer_live_gemini=use_live,
        api_key=saved_key,
        cleared_obligation_amount_inr=cleared_obligation_amount_inr,
    )
    if role == "customer":
        return out.customer_view
    if role == "officer":
        return out.officer_view
    if role == "workbench":
        return _build_rich_response(pipe, out, used_live=use_live)
    return DualAssessmentResponse(
        officer_view=out.officer_view,
        customer_view=out.customer_view,
    )


@app.post("/customer/chat", response_model=CustomerChatResponse)
def customer_chat(req: CustomerChatRequest) -> CustomerChatResponse:
    """Answer customer questions strictly over `CustomerView` and rotate non-repeating chips."""
    saved_key = _configured_env_api_key()
    reply = answer_customer_question(
        req.customer_view,
        req.question,
        prefer_live_gemini=bool(req.prefer_live_gemini and saved_key),
        api_key=saved_key,
        language=req.language,
        customer_offer_note=req.customer_offer_note,
    )
    updated_asked = [*req.asked_questions, req.question]
    next_chips = select_next_suggestions(
        req.customer_view,
        asked_questions=updated_asked,
        language=req.language,
        limit=3,
    )
    return CustomerChatResponse(
        application_id=req.customer_view.application_id,
        reply=reply,
        suggested_questions=next_chips,
    )


@app.post("/api/stt")
async def transcribe_voice_stt(
    audio_file: Annotated[UploadFile, File(...)],
    language: Annotated[SupportedLanguage, Form()] = "en",
) -> dict[str, str]:
    """Transcribe spoken customer audio (`webm`/`mp4`/`wav`/`ogg`) in `en`/`hi`/`mr`/`ta`/`te` via Gemini."""
    saved_key = _configured_env_api_key()
    if not saved_key:
        raise HTTPException(
            status_code=503,
            detail="Connect a Gemini API key to enable multilingual speech-to-text.",
        )

    audio_bytes = await audio_file.read(MAX_UPLOAD_BYTES + 1)
    if len(audio_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Audio clip exceeds 10 MB limit.")
    if len(audio_bytes) < 100:
        return {"transcript": ""}

    raw_ct = (audio_file.content_type or "audio/webm").split(";")[0].strip().lower()
    if not raw_ct.startswith("audio/"):
        raw_ct = "audio/webm"

    from google import genai
    from google.genai import errors as genai_errors
    from google.genai import types

    lang_label = LANGUAGE_NAMES.get(language, "English")
    prompt = (
        f"Transcribe the spoken user question accurately into {lang_label}. "
        "If nothing intelligible was spoken, return an empty string. "
        "Return ONLY the clean transcribed text — no quotes, labels, or explanations."
    )

    client = genai.Client(api_key=saved_key)
    for stt_model in ("gemini-3.5-flash-lite", "gemini-2.5-flash", "gemini-3.8-flash"):
        try:
            resp = client.models.generate_content(
                model=stt_model,
                contents=[
                    types.Part.from_bytes(data=audio_bytes, mime_type=raw_ct),
                    prompt,
                ],
                config=types.GenerateContentConfig(temperature=0.0, max_output_tokens=200),
            )
            transcript = scrub_text((resp.text or "").strip())
            return {"transcript": transcript}
        except (genai_errors.APIError, ValueError, OSError):
            continue

    raise HTTPException(status_code=503, detail="Speech transcription temporarily unavailable.")


@app.post("/api/tts")
def synthesize_voice_tts(req: TTSRequest) -> Response:
    """Generate natural multilingual Gemini TTS audio (`audio/wav`) via v1beta."""
    saved_key = _configured_env_api_key()
    if not saved_key:
        raise HTTPException(
            status_code=503,
            detail="Live Gemini key not set; client falls back to native browser speech synthesis.",
        )

    from google import genai
    from google.genai import errors as genai_errors
    from google.genai import types

    clean_text = scrub_text(req.text[:800]).strip()
    # If non-English language is selected and text still contains mostly ASCII English,
    # translate concisely first so the voice speaks naturally in the user's chosen language!
    ascii_ratio = sum(1 for ch in clean_text if ord(ch) < 128) / max(len(clean_text), 1)
    if req.language != "en" and ascii_ratio > 0.75:
        try:
            tr_client = genai.Client(api_key=saved_key)
            target_lang = LANGUAGE_NAMES.get(req.language, "Hindi")
            tr_resp = tr_client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=(
                    f"Translate the following customer loan guidance naturally into {target_lang} "
                    f"for spoken audio (plain text only, no markdown):\n{clean_text}"
                ),
            )
            if tr_resp and (tr_resp.text or "").strip():
                clean_text = scrub_text(tr_resp.text.strip())
        except (genai_errors.APIError, ValueError, OSError):
            pass

    # Gemini TTS models (`gemini-3.8-flash-tts`) live on `v1beta`
    tts_client = genai.Client(api_key=saved_key, http_options={"api_version": "v1beta"})
    for tts_model in (
        "gemini-3.8-flash-tts",
        "gemini-3.8-flash-lite-tts",
        "gemini-2.5-flash-preview-tts",
    ):
        try:
            resp = tts_client.models.generate_content(
                model=tts_model,
                contents=clean_text,
                config=types.GenerateContentConfig(
                    response_modalities=["AUDIO"],
                    speech_config=types.SpeechConfig(
                        voice_config=types.VoiceConfig(
                            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name="Kore")
                        )
                    ),
                ),
            )
            candidates = getattr(resp, "candidates", None) or []
            if candidates and candidates[0].content and candidates[0].content.parts:
                inline = candidates[0].content.parts[0].inline_data
                if inline and inline.data:
                    mime = (inline.mime_type or "").lower()
                    if "wav" in mime:
                        return Response(content=inline.data, media_type="audio/wav")
                    wav_buf = io.BytesIO()
                    with wave.open(wav_buf, "wb") as wf:
                        wf.setnchannels(1)
                        wf.setsampwidth(2)
                        wf.setframerate(24000)
                        wf.writeframes(inline.data)
                    return Response(content=wav_buf.getvalue(), media_type="audio/wav")
        except (genai_errors.APIError, ValueError, OSError, AttributeError):
            continue

    raise HTTPException(
        status_code=503,
        detail="Gemini TTS unavailable on this key tier; using browser speech synthesis.",
    )


if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")


@app.get("/", include_in_schema=False)
def serve_webapp() -> FileResponse:
    index_path = WEB_DIR / "index.html"
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Web UI assets not found.")
    return FileResponse(index_path)
