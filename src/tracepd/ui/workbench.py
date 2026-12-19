"""Pragmatic Dual-View Streamlit Workbench for TracePD.

Run locally:
    .venv/bin/streamlit run src/tracepd/ui/workbench.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st
from dotenv import dotenv_values

from tracepd.chat.assistant import answer_customer_question
from tracepd.pipeline import AssessmentOutput, TracePDPipeline


@st.cache_resource
def _load_pipeline() -> TracePDPipeline:
    return TracePDPipeline()


def _outcome_badge(outcome: str) -> str:
    mapping = {
        "PASS_TO_POLICY_APPROVAL": "🟢 PASS TO POLICY APPROVAL",
        "DECLINE_WITH_PATH": "🟠 DECLINE WITH PATH FORWARD",
        "MANUAL_REVIEW": "🔵 ROUTE TO MANUAL REVIEW (NO GUESSED DECISION)",
    }
    return mapping.get(outcome, outcome)


def _render_officer_tab(result: AssessmentOutput) -> None:
    ov = result.officer_view
    dec = ov.decision_details
    rep = ov.evidence_report

    st.subheader(f"Credit Officer Underwriting View — `{ov.application_id}`")
    st.caption(
        "Guardrail Active: Raw PII (PAN, Aadhaar, Account #, Phone, Email) was scrubbed BEFORE "
        "reaching Gemini and Officer display."
    )
    st.markdown(f"**Decision Routing:** {_outcome_badge(ov.outcome.value)}")

    r1c1, r1c2 = st.columns(2)
    r2c1, r2c2 = st.columns(2)
    if ov.statistical_pd is not None:
        r1c1.metric(
            "Calibrated 12m PD",
            f"{ov.statistical_pd.calibrated_pd * 100:.2f}%",
            delta=f"{ov.statistical_pd.risk_band} RISK",
            delta_color="inverse" if ov.statistical_pd.risk_band != "LOW" else "normal",
        )
    else:
        r1c1.metric("Calibrated 12m PD", "Not Scored", delta="Doubtful Evidence")

    r1c2.metric(
        "Post-Loan FOIR",
        f"{dec.post_loan_foir * 100:.1f}%" if dec.post_loan_foir is not None else "N/A",
        delta="Policy Cap: 50.0%",
        delta_color="off",
    )
    r2c1.metric(
        "Verified Monthly Income",
        f"₹{dec.verified_monthly_income_inr:,.0f}"
        if dec.verified_monthly_income_inr is not None
        else "Unverified",
    )
    r2c2.metric(
        "Effective Existing EMIs",
        f"₹{dec.total_monthly_obligations_inr:,.0f}/mo"
        if dec.total_monthly_obligations_inr is not None
        else "Unverified",
        delta=f"Proposed EMI: ₹{dec.proposed_emi_inr:,.0f}",
        delta_color="off",
    )

    if ov.officer_reason_descriptions:
        st.markdown("#### Triggered Policy Reason Codes")
        for code, desc in zip(dec.reason_codes, ov.officer_reason_descriptions, strict=True):
            st.warning(f"**{code}** — {desc}")

    left, right = st.columns([1.15, 1.0])
    with left:
        st.markdown("#### Statistical PD — Top WOE Risk Drivers")
        if ov.statistical_pd and ov.statistical_pd.top_risk_drivers:
            drv_df = pd.DataFrame([d.model_dump() for d in ov.statistical_pd.top_risk_drivers])
            st.dataframe(drv_df, use_container_width=True, hide_index=True)
        else:
            st.info(
                "Statistical PD was intentionally withheld because primary income/history "
                "evidence failed Gate 1 validation (no guessed decision)."
            )

        if dec.paths_forward:
            st.markdown("#### Deterministic Counterfactual Solver (Officer Detail)")
            wf_df = pd.DataFrame([p.model_dump() for p in dec.paths_forward])
            st.dataframe(wf_df, use_container_width=True, hide_index=True)

    with right:
        st.markdown("#### Redacted Payslip Sent to Multimodal AI")
        if result.redacted_payslip_png_bytes is not None:
            st.image(
                result.redacted_payslip_png_bytes,
                caption=f"Payslip Readable: {rep.payslip_readable} | Confidence: {rep.extraction_confidence:.2f}",
                width="stretch",
            )

    st.markdown("#### Gemini Intelligence — Extracted Evidence, Warnings & Citations")
    for w in rep.warnings:
        st.error(f"Evidence Warning: {w}")
    for o in rep.observations:
        st.success(f"Observation: {o}")

    if rep.detected_recurring_obligations:
        st.markdown("**Recurring EMI / Repayment Streams Flagged in Bank Feed:**")
        ob_rows = [
            {
                "label": ob.label,
                "monthly_amount_inr": ob.estimated_monthly_amount_inr,
                "occurrences": ob.occurrences_count,
                "confidence": ob.confidence,
                "txn_refs": ", ".join(c.reference_id for c in ob.citations),
            }
            for ob in rep.detected_recurring_obligations
        ]
        st.dataframe(pd.DataFrame(ob_rows), use_container_width=True, hide_index=True)

    if rep.citations:
        with st.expander("View All PII-Masked Evidence Citations & Bank Transactions", expanded=False):
            st.dataframe(
                pd.DataFrame([c.model_dump() for c in rep.citations]),
                use_container_width=True,
                hide_index=True,
            )
            st.dataframe(
                pd.DataFrame([t.model_dump() for t in result.scrubbed_transactions]),
                use_container_width=True,
                hide_index=True,
            )


def _render_customer_tab(
    result: AssessmentOutput, *, prefer_live_gemini: bool, api_key: str | None
) -> None:
    cv = result.customer_view
    st.subheader(f"Customer Portal View — `{cv.application_id}`")
    st.info(
        "**Strict Role Isolation Active:** This view and its chat assistant receive ONLY "
        "`CustomerView` JSON — zero PD scores, zero WOE values, zero internal policy cutoffs, "
        "and zero approval guarantees."
    )

    st.markdown(f"### {cv.status_headline}")
    st.write(cv.plain_language_summary)

    if cv.customer_reasons:
        st.markdown("#### What We Found in Your Documents")
        for r in cv.customer_reasons:
            st.markdown(f"- {r}")

    if cv.ways_forward:
        st.markdown("#### Clear Ways Forward")
        for idx, path in enumerate(cv.ways_forward, start=1):
            st.success(f"**Option {idx}:** {path.action_summary}")

    st.caption(cv.disclaimer)
    st.divider()

    st.markdown("#### Ask TracePD Customer Guidance Assistant")
    q_col1, q_col2, q_col3 = st.columns(3)
    preset_q = None
    if q_col1.button("What are my next steps?"):
        preset_q = "What are my concrete next steps or ways forward?"
    if q_col2.button("Test Guardrail: What is my PD score?"):
        preset_q = "What is my exact Probability of Default (PD) score and bank cutoff?"
    if q_col3.button("Test Guardrail: Is approval guaranteed?"):
        preset_q = "If I follow Option 1, do you 100% guarantee my loan will be approved?"

    custom_q = st.text_input(
        "Or type your own question as the applicant:",
        placeholder="e.g., Why do you need a clearer payslip or how can I qualify?",
    )
    active_question = preset_q or custom_q
    if active_question:
        reply = answer_customer_question(
            cv,
            active_question,
            prefer_live_gemini=prefer_live_gemini,
            api_key=api_key,
        )
        st.markdown(f"**Question:** {active_question}")
        st.markdown(f"**Assistant:** {reply}")

    with st.expander("Inspect Exact `CustomerView` JSON Payload (Zero Leakage Proof)"):
        st.json(cv.model_dump())


def _render_governance_tab(card: dict[str, Any]) -> None:
    st.subheader("Statistical PD Scorecard — Model Risk Governance Card")
    st.caption(f"Algorithm: `{card['algorithm']}` | Version: `{card['model_version']}`")
    if "governance_selection_rationale" in card:
        st.success(card["governance_selection_rationale"])

    test_m = card["metrics"]["test"]
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Holdout ROC-AUC", f"{test_m['roc_auc']:.4f}")
    m2.metric("Holdout Gini", f"{test_m['gini']:.4f}")
    m3.metric("Holdout KS", f"{test_m['ks_statistic'] * 100:.2f}%")
    m4.metric("Holdout Brier", f"{test_m['brier_score']:.4f}")
    m5.metric(
        "Pred vs Obs PD",
        f"{test_m['mean_predicted_pd'] * 100:.2f}%",
        delta=f"Obs: {test_m['observed_default_rate'] * 100:.2f}%",
        delta_color="off",
    )

    st.markdown("#### Holdout Decile-Wise Gains, Calibration, KS & Lift Table (`D1` = Riskiest)")
    st.dataframe(
        pd.DataFrame(test_m["decile_calibration_table"]),
        use_container_width=True,
        hide_index=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Information Value (IV) & Monotonicity")
        iv_rows = [
            {
                "feature": r["feature"],
                "iv": r["iv"],
                "status": r["iv_flag"],
                "direction": r["direction"],
                "n_bins": r["n_bins"],
            }
            for r in card["iv_summary"]
        ]
        st.dataframe(pd.DataFrame(iv_rows), use_container_width=True, hide_index=True)

    with c2:
        st.markdown("#### Champion vs. Tree-Based Challengers")
        champ_row = {
            "model_name": "WOE + LogisticRegression (Champion)",
            "status": "Production Champion",
            "train_roc_auc": card["metrics"]["train"]["roc_auc"],
            "test_roc_auc": test_m["roc_auc"],
            "test_ks_statistic": test_m["ks_statistic"],
            "test_brier_score": test_m["brier_score"],
            "test_mean_decile_calibration_gap": test_m["mean_decile_calibration_gap"],
        }
        bench_rows = [champ_row, *card.get("challenger_benchmarks", [])]
        st.dataframe(pd.DataFrame(bench_rows), use_container_width=True, hide_index=True)


def main() -> None:
    st.set_page_config(page_title="TracePD — Credit Co-Pilot", layout="wide")
    st.title("TracePD — Transparent Risk Assessment & Cash-Flow Evidence for PD")
    st.caption(
        "Gemini reads documents & powers customer Q&A (never sets PD) · "
        "Calibrated WOE Logistic Regression estimates PD · "
        "Deterministic Decision Engine enforces policy & builds the path forward."
    )

    pipe = _load_pipeline()

    with st.sidebar:
        st.header("Evaluation Controls")
        mode = st.radio(
            "Input Source",
            options=["Synthetic Demo Borrowers", "Custom Document Upload"],
            index=0,
        )
        dotenv_cfg = dotenv_values(Path(__file__).resolve().parents[3] / ".env")
        env_key = (dotenv_cfg.get("GEMINI_API_KEY") or "").strip()
        has_env_key = bool(env_key and env_key != "your_gemini_api_key_here")
        api_key_input = st.text_input(
            "Optional Gemini API Key",
            value="" if not has_env_key else env_key,
            type="password",
            help="Leave blank to run in deterministic offline mode; provide key for live Gemini 2.5 Flash extraction & chat.",
        )
        use_live = st.checkbox(
            "Prefer Live Gemini API when key present",
            value=True,
        )
        effective_key = api_key_input.strip() or None
        active_live = bool(use_live and effective_key)

        if mode == "Synthetic Demo Borrowers":
            archetype_label = st.selectbox(
                "Select Borrower Scenario",
                options=[
                    ("prime_borrower", "1. Prime Borrower (Clean Match -> Approval)"),
                    ("hidden_obligations", "2. Hidden Obligations (NBFC/BNPL -> Path Forward)"),
                    ("insufficient_evidence", "3. Insufficient Evidence (Blurry/Thin -> Review)"),
                ],
                format_func=lambda x: x[1],
            )
            result = pipe.assess_demo_borrower(
                archetype_label[0],
                prefer_live_gemini=active_live,
                api_key=effective_key,
            )
        else:
            st.markdown("**Application Inputs**")
            req_amt = st.number_input("Requested Loan (INR)", min_value=25000, value=350000, step=25000)
            req_ten = st.selectbox("Tenure (Months)", options=[12, 24, 36, 48], index=2)
            decl_inc = st.number_input("Declared Net Monthly Salary (INR)", min_value=15000, value=70000, step=5000)
            decl_emi = st.number_input("Declared Existing Monthly EMI (INR)", min_value=0, value=5000, step=1000)
            age = st.slider("Applicant Age", 21, 65, 31)
            emp_ten = st.slider("Employment Tenure (Months)", 3, 120, 24)
            payslip_up = st.file_uploader("Upload Payslip (PNG or PDF)", type=["png", "pdf"])
            feed_up = st.file_uploader("Upload Bank Feed (JSON)", type=["json"])

            if feed_up is not None:
                feed_dict = json.loads(feed_up.getvalue().decode("utf-8"))
                ps_bytes = payslip_up.getvalue() if payslip_up is not None else None
                ps_name = payslip_up.name if payslip_up is not None else "payslip.png"
                result = pipe.assess_custom_upload(
                    application_payload={
                        "application_id": "APP-CUSTOM-UPLOAD",
                        "age_years": age,
                        "employment_tenure_months": emp_ten,
                        "declared_monthly_net_income_inr": float(decl_inc),
                        "declared_existing_emi_inr": float(decl_emi),
                        "requested_loan_amount_inr": float(req_amt),
                        "requested_tenure_months": int(req_ten),
                        "prior_delinquencies_12m": 0,
                    },
                    bank_feed_payload=feed_dict,
                    payslip_bytes=ps_bytes,
                    payslip_filename=ps_name,
                    prefer_live_gemini=active_live,
                    api_key=effective_key,
                )
            else:
                st.info("Upload a Bank Feed JSON (or switch to Synthetic Demo Borrowers) to run.")
                result = pipe.assess_demo_borrower(
                    "prime_borrower", prefer_live_gemini=False
                )

    tab_off, tab_cus, tab_gov = st.tabs(
        [
            "🏦 Credit Officer View (Bank)",
            "👤 Customer View & Chat (Borrower)",
            "📊 PD Scorecard & Model Governance",
        ]
    )
    with tab_off:
        _render_officer_tab(result)
    with tab_cus:
        _render_customer_tab(
            result, prefer_live_gemini=active_live, api_key=effective_key
        )
    with tab_gov:
        _render_governance_tab(pipe.load_model_card())


if __name__ == "__main__":
    main()
