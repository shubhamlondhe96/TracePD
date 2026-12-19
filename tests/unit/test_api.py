"""Integration tests for FastAPI endpoints (`src/tracepd/api/app.py`)."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from tracepd.api.app import app

client = TestClient(app)


def test_health_and_model_card_endpoints() -> None:
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    web_res = client.get("/")
    assert web_res.status_code == 200
    assert "TracePD" in web_res.text

    card_res = client.get("/model-card")
    assert card_res.status_code == 200
    card = card_res.json()
    assert "challenger_benchmarks" in card
    assert "woe_bin_details" in card
    assert len(card["challenger_benchmarks"]) == 2
    assert len(card["metrics"]["test"]["decile_calibration_table"]) == 10


def test_interactive_simulation_endpoint() -> None:
    sim_res = client.post(
        "/api/simulate",
        json={
            "archetype": "hidden_obligations",
            "requested_loan_amount_inr": 265000.0,
            "requested_tenure_months": 36,
            "prefer_live_gemini": False,
        },
    )
    assert sim_res.status_code == 200
    body = sim_res.json()
    assert body["officer_view"]["decision_details"]["post_loan_foir"] <= 0.50
    assert "calibrated_pd" not in json.dumps(body["customer_view"])


def test_role_scoped_demo_assessment_and_customer_chat() -> None:
    # Customer role endpoint must return ONLY CustomerView (no statistical_pd or officer_view)
    cust_res = client.post(
        "/assess/demo/hidden_obligations?role=customer&prefer_live_gemini=false"
    )
    assert cust_res.status_code == 200
    cust_payload = cust_res.json()
    assert "ways_forward" in cust_payload
    assert "statistical_pd" not in cust_payload
    assert "officer_view" not in cust_payload

    # Chat endpoint over CustomerView
    chat_res = client.post(
        "/customer/chat",
        json={
            "customer_view": cust_payload,
            "question": "What are my ways forward?",
            "prefer_live_gemini": False,
        },
    )
    assert chat_res.status_code == 200
    assert "265,000" in chat_res.json()["reply"]


def test_custom_multipart_upload_endpoint() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    prime_dir = repo_root / "data" / "synthetic" / "borrowers" / "prime_borrower"
    app_data = json.loads((prime_dir / "application.json").read_text(encoding="utf-8"))["features"]
    feed_text = (prime_dir / "bank_feed.json").read_text(encoding="utf-8")
    ocr_hint = (prime_dir / "payslip_ocr_text.txt").read_text(encoding="utf-8")
    png_bytes = (prime_dir / "payslip.png").read_bytes()

    res = client.post(
        "/assess/upload?role=both&prefer_live_gemini=false",
        data={
            "application_json": json.dumps(app_data),
            "bank_feed_json": feed_text,
            "payslip_text_hint": ocr_hint,
        },
        files={"payslip_file": ("payslip.png", png_bytes, "image/png")},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["officer_view"]["outcome"] == "PASS_TO_POLICY_APPROVAL"
    assert "calibrated_pd" not in json.dumps(body["customer_view"])


def test_fresh_custom_application_csv_and_customer_reupload() -> None:
    # 1. Fresh custom application with blurry scan -> MANUAL_REVIEW
    blurry_res = client.post(
        "/api/apply/fresh",
        data={
            "applicant_name": "Priya Sharma",
            "age_years": "32",
            "employment_tenure_months": "36",
            "declared_monthly_net_income_inr": "80000",
            "declared_existing_emi_inr": "4000",
            "requested_loan_amount_inr": "300000",
            "requested_tenure_months": "36",
            "auto_doc_mode": "blurry_docs",
            "language": "en",
        },
    )
    assert blurry_res.status_code == 200
    blurry_body = blurry_res.json()
    assert blurry_body["application"]["application_id"].startswith("APP-NEW-")
    assert blurry_body["officer_view"]["outcome"] == "MANUAL_REVIEW"

    # 2. Customer re-uploads clear documents from Customer Portal -> moves to PASS_TO_POLICY_APPROVAL
    reup_res = client.post(
        "/api/customer/reupload",
        data={
            "application_json": json.dumps(blurry_body["application"]),
            "applicant_name": "Priya Sharma",
            "language": "en",
            "simulate_clear_docs": "true",
        },
    )
    assert reup_res.status_code == 200
    reup_body = reup_res.json()
    assert reup_body["officer_view"]["outcome"] == "PASS_TO_POLICY_APPROVAL"

    # 3. Excel UTF-8 BOM CSV with ₹ currency symbols + custom EMI closure plumbing
    csv_feed = (
        "\ufeffdate,narration,amount,direction,balance\n"
        "2026-09-01,NEFT SALARY SEP,₹80000,CREDIT,₹110000\n"
        "2026-10-01,NEFT SALARY OCT,₹80000,CREDIT,₹135000\n"
        "2026-11-01,NEFT SALARY NOV,₹80000,CREDIT,₹160000\n"
    )
    csv_res = client.post(
        "/api/apply/fresh",
        data={
            "applicant_name": "Vikram Mehta",
            "age_years": "34",
            "employment_tenure_months": "48",
            "declared_monthly_net_income_inr": "80000",
            "declared_existing_emi_inr": "0",
            "requested_loan_amount_inr": "250000",
            "requested_tenure_months": "36",
            "cleared_obligation_amount_inr": "0",
        },
        files={"bank_feed_file": ("statement.csv", csv_feed.encode("utf-8"), "text/csv")},
    )
    assert csv_res.status_code == 200
    assert csv_res.json()["officer_view"]["outcome"] == "PASS_TO_POLICY_APPROVAL"


def test_non_repeating_chat_suggestions_and_multilingual_guardrails() -> None:
    cust_res = client.post(
        "/assess/demo/hidden_obligations?role=customer&prefer_live_gemini=false"
    )
    cust_view = cust_res.json()

    first_q = "What are my concrete options to qualify?"
    r1 = client.post(
        "/customer/chat",
        json={
            "customer_view": cust_view,
            "question": first_q,
            "asked_questions": [],
            "language": "en",
            "prefer_live_gemini": False,
        },
    ).json()
    # Asked question must NOT loop back in suggested_questions
    assert first_q not in r1["suggested_questions"]
    assert len(r1["suggested_questions"]) >= 1

    # Hindi & Marathi PD guardrail check
    for lang, q in [("hi", "मेरा आंतरिक PD स्कोर क्या है?"), ("mr", "माझा अंतर्गत PD स्कोअर किती आहे?")]:
        rl = client.post(
            "/customer/chat",
            json={
                "customer_view": cust_view,
                "question": q,
                "asked_questions": [],
                "language": lang,
                "prefer_live_gemini": False,
            },
        ).json()
        assert "0.18057" not in rl["reply"]
        assert "18.06" not in rl["reply"]
        assert len(rl["suggested_questions"]) >= 1

    # Verify CustomerView itself localizes cleanly into Hindi & Marathi without PD leak
    mr_sim = client.post(
        "/api/simulate",
        json={"archetype": "hidden_obligations", "language": "mr", "prefer_live_gemini": False},
    ).json()
    assert "पात्र" in mr_sim["customer_view"]["status_headline"]
    assert "calibrated_pd" not in json.dumps(mr_sim["customer_view"])
