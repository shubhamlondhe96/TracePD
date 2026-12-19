"""End-to-end 4-layer TracePD orchestration pipeline."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from dotenv import load_dotenv, set_key

from tracepd.decision.engine import evaluate_application, load_credit_policy
from tracepd.ingest.loader import (
    ScrubbedEvidenceBundle,
    build_scrubbed_bundle,
    load_borrower_bundle_from_dir,
)
from tracepd.intelligence.extractor import extract_evidence_report
from tracepd.pd_model.scorecard import TracePDScorecard
from tracepd.schemas import (
    ApplicationFeatures,
    BankTransaction,
    CreditOfficerView,
    CustomerView,
    DetectedObligation,
)
from tracepd.views.projector import project_two_views

load_dotenv()


@dataclass
class AssessmentOutput:
    application: ApplicationFeatures
    officer_view: CreditOfficerView
    customer_view: CustomerView
    scrubbed_transactions: list[BankTransaction]
    redacted_payslip_png_bytes: bytes | None


def verify_and_save_gemini_key(api_key: str, env_path: Path) -> tuple[bool, str]:
    """Test a Gemini API key live against supported models and persist it to `.env` if valid."""
    cleaned = api_key.strip()
    if not cleaned or cleaned == "your_gemini_api_key_here":
        return False, "Please paste a valid Gemini API key starting with 'AIza...'."

    from google import genai
    from google.genai import errors as genai_errors

    client = genai.Client(api_key=cleaned)
    candidates = ["gemini-2.5-flash", "gemini-helium", "gemini-3.5-flash-lite"]
    last_err = "Unknown API error"
    for model_id in candidates:
        try:
            resp = client.models.generate_content(
                model=model_id,
                contents="Reply with the single word READY.",
            )
            if resp and (resp.text or "").strip():
                if not env_path.exists():
                    env_path.write_text("", encoding="utf-8")
                set_key(str(env_path), "GEMINI_API_KEY", cleaned)
                os.environ["GEMINI_API_KEY"] = cleaned
                return True, f"Saved to .env & verified live with `{model_id}`!"
        except (genai_errors.APIError, ValueError, OSError) as exc:
            safe_msg = str(exc).replace(cleaned, "[REDACTED_KEY]")
            last_err = f"{model_id}: {safe_msg[:180]}"
            continue

    return False, f"Key test failed ({last_err})"


def resolve_repo_root() -> Path:
    env_root = os.getenv("TRACEPD_ROOT", "").strip()
    if env_root:
        p = Path(env_root).resolve()
        if (p / "configs" / "credit_policy.yaml").exists():
            return p
    candidate = Path(__file__).resolve().parents[2]
    if (candidate / "configs" / "credit_policy.yaml").exists():
        return candidate
    cwd = Path.cwd().resolve()
    if (cwd / "configs" / "credit_policy.yaml").exists():
        return cwd
    return candidate


class TracePDPipeline:
    """Coordinates Layer 1 (Ingest/PII) -> Layer 2 (Gemini + PD) -> Layer 3 (Policy) -> Layer 4 (Views)."""

    def __init__(self, repo_root: Path | None = None) -> None:
        self.repo_root = repo_root or resolve_repo_root()
        self.policy_path = self.repo_root / "configs" / "credit_policy.yaml"
        self.policy = load_credit_policy(self.policy_path)
        self.scorecard = TracePDScorecard.load_or_train(self.repo_root)

    def get_demo_application_defaults(self, archetype: str) -> ApplicationFeatures:
        folder = self.repo_root / "data" / "synthetic" / "borrowers" / archetype
        raw = json.loads((folder / "application.json").read_text(encoding="utf-8"))
        return ApplicationFeatures.model_validate(raw.get("features", raw))

    def get_demo_bank_feed_json(self, archetype: str) -> str:
        folder = self.repo_root / "data" / "synthetic" / "borrowers" / archetype
        return (folder / "bank_feed.json").read_text(encoding="utf-8")

    def assess_bundle(
        self,
        bundle: ScrubbedEvidenceBundle,
        *,
        prefer_live_gemini: bool = True,
        api_key: str | None = None,
        cleared_obligation_amount_inr: float = 0.0,
    ) -> AssessmentOutput:
        evidence_report = extract_evidence_report(
            bundle,
            prefer_live_gemini=prefer_live_gemini,
            api_key=api_key,
        )

        # Optional interactive simulation: remove one closed obligation stream
        if cleared_obligation_amount_inr > 0 and evidence_report.detected_recurring_obligations:
            remaining: list[DetectedObligation] = []
            cleared_once = False
            for ob in evidence_report.detected_recurring_obligations:
                if (
                    not cleared_once
                    and abs(ob.estimated_monthly_amount_inr - cleared_obligation_amount_inr) < 1.0
                ):
                    cleared_once = True
                    continue
                remaining.append(ob)
            evidence_report = evidence_report.model_copy(
                update={"detected_recurring_obligations": remaining}
            )

        artifacts = evaluate_application(
            application=bundle.application,
            evidence_report=evidence_report,
            transactions=bundle.transactions,
            scorecard=self.scorecard,
            policy=self.policy,
        )
        officer_view, customer_view = project_two_views(
            application_id=bundle.application.application_id,
            evidence_report=evidence_report,
            artifacts=artifacts,
        )
        return AssessmentOutput(
            application=bundle.application,
            officer_view=officer_view,
            customer_view=customer_view,
            scrubbed_transactions=bundle.transactions,
            redacted_payslip_png_bytes=bundle.redacted_payslip_png_bytes,
        )

    def assess_demo_borrower(
        self,
        archetype: str,
        *,
        prefer_live_gemini: bool = True,
        api_key: str | None = None,
        application_overrides: dict[str, Any] | None = None,
        cleared_obligation_amount_inr: float = 0.0,
    ) -> AssessmentOutput:
        folder = self.repo_root / "data" / "synthetic" / "borrowers" / archetype
        if not folder.exists():
            raise FileNotFoundError(f"Unknown demo borrower archetype: {archetype}")
        bundle = load_borrower_bundle_from_dir(folder)
        if application_overrides:
            merged = {**bundle.application.model_dump(), **application_overrides}
            bundle.application = ApplicationFeatures.model_validate(merged)
        return self.assess_bundle(
            bundle,
            prefer_live_gemini=prefer_live_gemini,
            api_key=api_key,
            cleared_obligation_amount_inr=cleared_obligation_amount_inr,
        )

    def assess_custom_upload(
        self,
        *,
        application_payload: dict[str, Any],
        bank_feed_payload: dict[str, Any],
        payslip_bytes: bytes | None = None,
        payslip_filename: str = "payslip.png",
        payslip_text_hint: str = "",
        prefer_live_gemini: bool = True,
        api_key: str | None = None,
        cleared_obligation_amount_inr: float = 0.0,
    ) -> AssessmentOutput:
        bundle = build_scrubbed_bundle(
            application_payload=application_payload,
            bank_feed_payload=bank_feed_payload,
            payslip_bytes=payslip_bytes,
            payslip_filename=payslip_filename,
            payslip_text_hint=payslip_text_hint,
        )
        return self.assess_bundle(
            bundle,
            prefer_live_gemini=prefer_live_gemini,
            api_key=api_key,
            cleared_obligation_amount_inr=cleared_obligation_amount_inr,
        )

    def load_model_card(self) -> dict[str, Any]:
        card_path = self.repo_root / "models" / "model_card.json"
        if not card_path.exists():
            TracePDScorecard.load_or_train(self.repo_root)
        data: dict[str, Any] = json.loads(card_path.read_text(encoding="utf-8"))
        return data
