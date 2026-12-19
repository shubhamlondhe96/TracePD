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

    card_res = client.get("/model-card")
    assert card_res.status_code == 200
    card = card_res.json()
    assert "challenger_benchmarks" in card
    assert len(card["challenger_benchmarks"]) == 2
    assert len(card["metrics"]["test"]["decile_calibration_table"]) == 10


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
