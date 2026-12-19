"""End-to-end 4-layer TracePD orchestration pipeline."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from tracepd.decision.engine import evaluate_application, load_credit_policy
from tracepd.ingest.loader import (
    ScrubbedEvidenceBundle,
    build_scrubbed_bundle,
    load_borrower_bundle_from_dir,
)
from tracepd.intelligence.extractor import extract_evidence_report
from tracepd.pd_model.scorecard import TracePDScorecard
from tracepd.schemas import BankTransaction, CreditOfficerView, CustomerView
from tracepd.views.projector import project_two_views

load_dotenv()


@dataclass
class AssessmentOutput:
    officer_view: CreditOfficerView
    customer_view: CustomerView
    scrubbed_transactions: list[BankTransaction]
    redacted_payslip_png_bytes: bytes | None


class TracePDPipeline:
    """Coordinates Layer 1 (Ingest/PII) -> Layer 2 (Gemini + PD) -> Layer 3 (Policy) -> Layer 4 (Views)."""

    def __init__(self, repo_root: Path | None = None) -> None:
        self.repo_root = repo_root or Path(__file__).resolve().parents[2]
        self.policy_path = self.repo_root / "configs" / "credit_policy.yaml"
        self.policy = load_credit_policy(self.policy_path)
        self.scorecard = TracePDScorecard.load_or_train(self.repo_root)

    def assess_bundle(
        self,
        bundle: ScrubbedEvidenceBundle,
        *,
        prefer_live_gemini: bool = True,
        api_key: str | None = None,
    ) -> AssessmentOutput:
        evidence_report = extract_evidence_report(
            bundle,
            prefer_live_gemini=prefer_live_gemini,
            api_key=api_key,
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
    ) -> AssessmentOutput:
        folder = self.repo_root / "data" / "synthetic" / "borrowers" / archetype
        if not folder.exists():
            raise FileNotFoundError(f"Unknown demo borrower archetype: {archetype}")
        bundle = load_borrower_bundle_from_dir(folder)
        return self.assess_bundle(
            bundle, prefer_live_gemini=prefer_live_gemini, api_key=api_key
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
    ) -> AssessmentOutput:
        bundle = build_scrubbed_bundle(
            application_payload=application_payload,
            bank_feed_payload=bank_feed_payload,
            payslip_bytes=payslip_bytes,
            payslip_filename=payslip_filename,
            payslip_text_hint=payslip_text_hint,
        )
        return self.assess_bundle(
            bundle, prefer_live_gemini=prefer_live_gemini, api_key=api_key
        )

    def load_model_card(self) -> dict[str, Any]:
        card_path = self.repo_root / "models" / "model_card.json"
        if not card_path.exists():
            TracePDScorecard.load_or_train(self.repo_root)
        data: dict[str, Any] = json.loads(card_path.read_text(encoding="utf-8"))
        return data
