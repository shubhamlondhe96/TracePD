"""FastAPI service exposing TracePD's strict role-isolated endpoints (Cloud Run ready)."""

from __future__ import annotations

import json
import os
from functools import lru_cache
from typing import Annotated, Any, Literal

from fastapi import FastAPI, File, Form, HTTPException, Query, UploadFile
from pydantic import BaseModel, Field

from tracepd.chat.assistant import answer_customer_question
from tracepd.pipeline import TracePDPipeline
from tracepd.schemas import CreditOfficerView, CustomerView


@lru_cache(maxsize=1)
def get_pipeline() -> TracePDPipeline:
    return TracePDPipeline()


app = FastAPI(
    title="TracePD Credit Risk Co-Pilot API",
    version="0.1.0",
    description=(
        "Evidence-first credit risk co-pilot combining PII-masked Gemini document extraction, "
        "calibrated WOE Logistic Regression PD, and deterministic policy & What-If guidance."
    ),
)


class DualAssessmentResponse(BaseModel):
    officer_view: CreditOfficerView
    customer_view: CustomerView


class CustomerChatRequest(BaseModel):
    customer_view: CustomerView
    question: str = Field(..., min_length=1, max_length=1000)
    prefer_live_gemini: bool = True


class CustomerChatResponse(BaseModel):
    application_id: str
    reply: str


@app.get("/health")
def health_check() -> dict[str, Any]:
    pipe = get_pipeline()
    key = os.getenv("GEMINI_API_KEY", "").strip()
    return {
        "status": "ok",
        "model_version": pipe.scorecard.model_version,
        "policy_version": pipe.policy.get("policy_version", "1.0.0"),
        "live_gemini_configured": bool(key and key != "your_gemini_api_key_here"),
    }


@app.get("/model-card")
def get_model_card() -> dict[str, Any]:
    return get_pipeline().load_model_card()


@app.get("/demo/borrowers")
def list_demo_borrowers() -> list[dict[str, str]]:
    return [
        {
            "archetype": "prime_borrower",
            "title": "Prime Borrower",
            "description": "Clean salary match, low FOIR, zero hidden EMIs -> Policy Approval.",
        },
        {
            "archetype": "hidden_obligations",
            "title": "Hidden Obligations",
            "description": "Recurring NBFC & BNPL debits in bank feed -> Decline with Path Forward.",
        },
        {
            "archetype": "insufficient_evidence",
            "title": "Insufficient Evidence",
            "description": "Unreadable payslip & thin (<3m) bank feed -> Manual Review (no guess).",
        },
    ]


@app.post("/assess/demo/{archetype}")
def assess_demo(
    archetype: str,
    role: Annotated[Literal["both", "officer", "customer"], Query()] = "both",
    prefer_live_gemini: Annotated[bool, Query()] = True,
) -> CreditOfficerView | CustomerView | DualAssessmentResponse:
    """Assess one of the 3 canonical demo borrowers with role-scoped payload isolation."""
    try:
        out = get_pipeline().assess_demo_borrower(
            archetype, prefer_live_gemini=prefer_live_gemini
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
    role: Annotated[Literal["both", "officer", "customer"], Query()] = "both",
    prefer_live_gemini: Annotated[bool, Query()] = True,
) -> CreditOfficerView | CustomerView | DualAssessmentResponse:
    """Assess an uploaded payslip (PDF/PNG) + bank feed JSON + application features."""
    try:
        app_payload = json.loads(application_json)
        feed_payload = json.loads(bank_feed_json)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=400, detail=f"Invalid JSON input: {exc}") from exc

    file_bytes: bytes | None = None
    filename = "payslip.png"
    if payslip_file is not None:
        file_bytes = await payslip_file.read()
        filename = payslip_file.filename or "payslip.png"

    out = get_pipeline().assess_custom_upload(
        application_payload=app_payload,
        bank_feed_payload=feed_payload,
        payslip_bytes=file_bytes,
        payslip_filename=filename,
        payslip_text_hint=payslip_text_hint,
        prefer_live_gemini=prefer_live_gemini,
    )
    if role == "customer":
        return out.customer_view
    if role == "officer":
        return out.officer_view
    return DualAssessmentResponse(
        officer_view=out.officer_view,
        customer_view=out.customer_view,
    )


@app.post("/customer/chat", response_model=CustomerChatResponse)
def customer_chat(req: CustomerChatRequest) -> CustomerChatResponse:
    """Answer customer questions strictly over `CustomerView` (never sees PD or rules)."""
    reply = answer_customer_question(
        req.customer_view,
        req.question,
        prefer_live_gemini=req.prefer_live_gemini,
    )
    return CustomerChatResponse(
        application_id=req.customer_view.application_id,
        reply=reply,
    )
