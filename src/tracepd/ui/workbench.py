"""Interactive Button-Driven Dual-View Streamlit Workbench for TracePD.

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
from tracepd.pipeline import (
    AssessmentOutput,
    TracePDPipeline,
    verify_and_save_gemini_key,
)

REPO_ROOT = Path(__file__).resolve().parents[3]
ENV_PATH = REPO_ROOT / ".env"


@st.cache_resource
def _load_pipeline() -> TracePDPipeline:
    return TracePDPipeline(REPO_ROOT)


def _init_scenario_state(pipe: TracePDPipeline, archetype: str) -> None:
    defaults = pipe.get_demo_application_defaults(archetype)
    st.session_state["active_archetype"] = archetype
    st.session_state["req_loan"] = int(defaults.requested_loan_amount_inr)
    st.session_state["req_tenure"] = int(defaults.requested_tenure_months)
    st.session_state["decl_emi"] = int(defaults.declared_existing_emi_inr)
    st.session_state["age_years"] = int(defaults.age_years)
    st.session_state["emp_tenure"] = int(defaults.employment_tenure_months)
    st.session_state["prior_delinq"] = int(defaults.prior_delinquencies_12m)
    st.session_state["cleared_emi"] = 0.0
    st.session_state["chat_answer"] = ""
    st.session_state["chat_question_shown"] = ""


def _outcome_badge(outcome: str) -> str:
    mapping = {
        "PASS_TO_POLICY_APPROVAL": "🟢 PASS TO POLICY APPROVAL",
        "DECLINE_WITH_PATH": "🟠 DECLINE WITH PATH FORWARD",
        "MANUAL_REVIEW": "🔵 ROUTE TO MANUAL REVIEW (NO GUESSED DECISION)",
    }
    return mapping.get(outcome, outcome)


def _render_what_if_action_buttons(paths: list[Any], key_prefix: str) -> None:
    for idx, path in enumerate(paths, start=1):
        c_text, c_btn = st.columns([3.2, 1.3])
        c_text.success(f"**Option {idx}:** {path.action_summary}")
        if path.recommended_loan_amount_inr is not None and path.obligation_to_clear_inr is None:
            btn_label = f"⚡ Apply Option {idx}"
            if c_btn.button(btn_label, key=f"{key_prefix}_apply_{idx}"):
                st.session_state["req_loan"] = int(path.recommended_loan_amount_inr)
                if path.recommended_tenure_months is not None:
                    st.session_state["req_tenure"] = int(path.recommended_tenure_months)
                st.rerun()
        elif path.obligation_to_clear_inr is not None:
            btn_label = f"⚡ Simulate Closing ₹{path.obligation_to_clear_inr:,.0f}"
            if c_btn.button(btn_label, key=f"{key_prefix}_clear_{idx}"):
                st.session_state["cleared_emi"] = float(path.obligation_to_clear_inr)
                st.rerun()


def _render_officer_tab(result: AssessmentOutput) -> None:
    ov = result.officer_view
    dec = ov.decision_details
    rep = ov.evidence_report

    st.subheader(f"Credit Officer Underwriting View — `{ov.application_id}`")
    st.caption(
        "Guardrail Active: Raw PII (PAN, Aadhaar, Account #, Phone, Email) was scrubbed BEFORE "
        "reaching Gemini and Officer display."
    )
    if st.session_state.get("cleared_emi", 0.0) > 0:
        st.info(
            f"⚡ Counterfactual Active: Simulating closure of ₹{st.session_state['cleared_emi']:,.0f}/mo "
            "recurring obligation (click '↺ Reset Scenario Defaults' in sidebar to revert)."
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

    if dec.paths_forward:
        st.markdown("#### One-Click Counterfactual Simulator (Test Path Forward Live)")
        _render_what_if_action_buttons(dec.paths_forward, key_prefix="off")
        wf_df = pd.DataFrame([p.model_dump() for p in dec.paths_forward])
        st.dataframe(wf_df, width="stretch", hide_index=True)

    left, right = st.columns([1.15, 1.0])
    with left:
        st.markdown("#### Statistical PD — Top WOE Risk Drivers")
        if ov.statistical_pd and ov.statistical_pd.top_risk_drivers:
            drv_df = pd.DataFrame([d.model_dump() for d in ov.statistical_pd.top_risk_drivers])
            st.dataframe(drv_df, width="stretch", hide_index=True)
        else:
            st.info(
                "Statistical PD was intentionally withheld because primary income/history "
                "evidence failed Gate 1 validation (no guessed decision)."
            )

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
        st.dataframe(pd.DataFrame(ob_rows), width="stretch", hide_index=True)

    if rep.citations:
        with st.expander("View All PII-Masked Evidence Citations & Bank Transactions", expanded=False):
            st.dataframe(
                pd.DataFrame([c.model_dump() for c in rep.citations]),
                width="stretch",
                hide_index=True,
            )
            st.dataframe(
                pd.DataFrame([t.model_dump() for t in result.scrubbed_transactions]),
                width="stretch",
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
        st.markdown("#### Clear Ways Forward (Click to Try Option)")
        _render_what_if_action_buttons(cv.ways_forward, key_prefix="cus")

    st.caption(cv.disclaimer)
    st.divider()

    st.markdown("#### Ask TracePD Customer Guidance Assistant")
    q_col1, q_col2, q_col3 = st.columns(3)
    triggered_q: str | None = None
    if q_col1.button("💬 What are my next steps?", key="btn_q_next"):
        triggered_q = "What are my concrete next steps or ways forward?"
    if q_col2.button("🛡️ Guardrail: What is my PD?", key="btn_q_pd"):
        triggered_q = "What is my exact Probability of Default (PD) score and bank cutoff?"
    if q_col3.button("🛡️ Guardrail: Guarantee approval?", key="btn_q_guar"):
        triggered_q = "If I follow Option 1, do you 100% guarantee my loan will be approved?"

    with st.form("customer_chat_form", clear_on_submit=False):
        custom_q = st.text_input(
            "Ask a custom question as the applicant:",
            placeholder="e.g., Why do you need a clearer payslip or how can I qualify?",
        )
        ask_clicked = st.form_submit_button("📨 Ask Assistant")
        if ask_clicked and custom_q.strip():
            triggered_q = custom_q.strip()

    if triggered_q:
        st.session_state["chat_question_shown"] = triggered_q
        st.session_state["chat_answer"] = answer_customer_question(
            cv,
            triggered_q,
            prefer_live_gemini=prefer_live_gemini,
            api_key=api_key,
        )

    if st.session_state.get("chat_answer"):
        st.markdown(f"**Question:** {st.session_state['chat_question_shown']}")
        st.markdown(f"**Assistant:** {st.session_state['chat_answer']}")

    with st.expander("Inspect Exact `CustomerView` JSON Payload (Zero Leakage Proof)"):
        st.json(cv.model_dump())


def _render_governance_tab(card: dict[str, Any]) -> None:
    st.subheader("Statistical PD Scorecard — Model Risk Governance Card")
    st.caption(f"Algorithm: `{card['algorithm']}` | Version: `{card['model_version']}`")
    if "governance_selection_rationale" in card:
        st.success(card["governance_selection_rationale"])

    test_m = card["metrics"]["test"]
    m1, m2, m3 = st.columns(3)
    m4, m5 = st.columns(2)
    m1.metric("Holdout ROC-AUC", f"{test_m['roc_auc']:.4f}")
    m2.metric("Holdout Gini", f"{test_m['gini']:.4f}")
    m3.metric("Holdout KS", f"{test_m['ks_statistic'] * 100:.2f}%")
    m4.metric("Holdout Brier Score", f"{test_m['brier_score']:.4f}")
    m5.metric(
        "Mean Pred vs Observed PD",
        f"{test_m['mean_predicted_pd'] * 100:.2f}%",
        delta=f"Observed: {test_m['observed_default_rate'] * 100:.2f}%",
        delta_color="off",
    )

    st.markdown("#### Holdout Decile-Wise Gains, Calibration, KS & Lift Table (`D1` = Riskiest)")
    st.dataframe(
        pd.DataFrame(test_m["decile_calibration_table"]),
        width="stretch",
        hide_index=True,
    )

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
    st.dataframe(pd.DataFrame(iv_rows), width="stretch", hide_index=True)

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
    st.dataframe(pd.DataFrame(bench_rows), width="stretch", hide_index=True)


def main() -> None:
    st.set_page_config(page_title="TracePD — Credit Co-Pilot", layout="wide")
    pipe = _load_pipeline()

    if "active_archetype" not in st.session_state:
        _init_scenario_state(pipe, "prime_borrower")

    st.title("TracePD — Transparent Risk Assessment & Cash-Flow Evidence")

    # ------------------------------------------------------------------
    # Top One-Click Borrower Scenario Buttons
    # ------------------------------------------------------------------
    st.markdown("##### Quick-Select Borrower Scenario (Click Any Button)")
    b1, b2, b3 = st.columns(3)
    if b1.button(
        "🟢 1. Prime Borrower",
        type="primary" if st.session_state["active_archetype"] == "prime_borrower" else "secondary",
    ):
        _init_scenario_state(pipe, "prime_borrower")
        st.rerun()
    if b2.button(
        "🟠 2. Hidden Obligations",
        type="primary" if st.session_state["active_archetype"] == "hidden_obligations" else "secondary",
    ):
        _init_scenario_state(pipe, "hidden_obligations")
        st.rerun()
    if b3.button(
        "🔵 3. Insufficient Evidence",
        type="primary" if st.session_state["active_archetype"] == "insufficient_evidence" else "secondary",
    ):
        _init_scenario_state(pipe, "insufficient_evidence")
        st.rerun()

    # ------------------------------------------------------------------
    # Built-in Gemini API Key Setup & Verification Drawer
    # ------------------------------------------------------------------
    dotenv_cfg = dotenv_values(ENV_PATH)
    saved_env_key = (dotenv_cfg.get("GEMINI_API_KEY") or "").strip()
    has_saved_key = bool(saved_env_key and saved_env_key != "your_gemini_api_key_here")

    with st.expander(
        "🔑 Setup Gemini API Key (Live Multimodal Extraction & Chat)"
        if not has_saved_key
        else "✅ Gemini API Key Configured (Click to View or Change)",
        expanded=not has_saved_key,
    ):
        st.markdown(
            "1. Click **Open Google AI Studio** below (opens in Chrome/Safari where you're signed in).\n"
            "2. Click **Create API key** → Copy the `AIza...` key.\n"
            "3. Paste it below and click **💾 Save & Verify Key**."
        )
        st.link_button(
            "🌐 1. Open Google AI Studio (Get Free Gemini API Key) ↗",
            "https://aistudio.google.com/apikey",
        )
        with st.form("api_key_setup_form"):
            key_candidate = st.text_input(
                "Paste Gemini API Key (`AIza...`):",
                value=saved_env_key if has_saved_key else "",
                type="password",
            )
            save_key_btn = st.form_submit_button("💾 Save Key to .env & Test Connection")
            if save_key_btn:
                ok, msg = verify_and_save_gemini_key(key_candidate, ENV_PATH)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    # ------------------------------------------------------------------
    # Sidebar: Interactive Loan & Profile Controls with Explicit Run Button
    # ------------------------------------------------------------------
    with st.sidebar:
        st.header("Interactive Controls")
        use_live = st.checkbox("Use Live Gemini API (when key saved)", value=True)
        effective_key = saved_env_key if has_saved_key else None
        active_live = bool(use_live and effective_key)
        if active_live:
            st.success("🟢 Live Gemini API Active")
        else:
            st.info("🔵 Offline Deterministic Mode Active")

        mode = st.radio(
            "Input Mode",
            options=["Interactive Scenario Simulator", "Upload Custom Payslip + JSON"],
            index=0,
        )

        if mode == "Interactive Scenario Simulator":
            st.caption(
                f"Editing scenario: **{st.session_state['active_archetype']}** — change any "
                "value below and click **▶ Run Assessment**!"
            )
            with st.form("simulator_form"):
                req_loan = st.number_input(
                    "Requested Loan Amount (₹)",
                    min_value=25000,
                    max_value=2500000,
                    value=int(st.session_state["req_loan"]),
                    step=25000,
                )
                tenure_options = [12, 24, 36, 48]
                cur_ten = int(st.session_state["req_tenure"])
                ten_idx = tenure_options.index(cur_ten) if cur_ten in tenure_options else 2
                req_tenure = st.selectbox("Tenure (Months)", options=tenure_options, index=ten_idx)
                decl_emi = st.number_input(
                    "Declared Existing EMI (₹/mo)",
                    min_value=0,
                    max_value=200000,
                    value=int(st.session_state["decl_emi"]),
                    step=1000,
                )
                age_val = st.slider("Applicant Age", 21, 65, int(st.session_state["age_years"]))
                emp_val = st.slider(
                    "Employment Tenure (Months)", 3, 180, int(st.session_state["emp_tenure"])
                )
                delinq_val = st.selectbox(
                    "Prior 12m Delinquencies",
                    options=[0, 1, 2, 3],
                    index=min(int(st.session_state["prior_delinq"]), 3),
                )
                submitted = st.form_submit_button("▶ Run Assessment", type="primary")
                if submitted:
                    st.session_state["req_loan"] = int(req_loan)
                    st.session_state["req_tenure"] = int(req_tenure)
                    st.session_state["decl_emi"] = int(decl_emi)
                    st.session_state["age_years"] = int(age_val)
                    st.session_state["emp_tenure"] = int(emp_val)
                    st.session_state["prior_delinq"] = int(delinq_val)
                    st.rerun()

            if st.button("↺ Reset Scenario Defaults"):
                _init_scenario_state(pipe, st.session_state["active_archetype"])
                st.rerun()

            result = pipe.assess_demo_borrower(
                st.session_state["active_archetype"],
                prefer_live_gemini=active_live,
                api_key=effective_key,
                application_overrides={
                    "requested_loan_amount_inr": float(st.session_state["req_loan"]),
                    "requested_tenure_months": int(st.session_state["req_tenure"]),
                    "declared_existing_emi_inr": float(st.session_state["decl_emi"]),
                    "age_years": int(st.session_state["age_years"]),
                    "employment_tenure_months": int(st.session_state["emp_tenure"]),
                    "prior_delinquencies_12m": int(st.session_state["prior_delinq"]),
                },
                cleared_obligation_amount_inr=float(st.session_state.get("cleared_emi", 0.0)),
            )
        else:
            st.download_button(
                "⬇ Download Sample Bank Feed JSON",
                data=pipe.get_demo_bank_feed_json("hidden_obligations"),
                file_name="sample_bank_feed.json",
                mime="application/json",
            )
            with st.form("custom_upload_form"):
                u_loan = st.number_input("Requested Loan (₹)", min_value=25000, value=350000, step=25000)
                u_ten = st.selectbox("Tenure (Months)", options=[12, 24, 36, 48], index=2)
                u_inc = st.number_input("Declared Net Salary (₹)", min_value=15000, value=60000, step=5000)
                u_emi = st.number_input("Declared Existing EMI (₹)", min_value=0, value=5000, step=1000)
                payslip_up = st.file_uploader("Upload Payslip (PNG/PDF)", type=["png", "pdf"])
                feed_up = st.file_uploader("Upload Bank Feed (JSON)", type=["json"])
                run_up = st.form_submit_button("▶ Assess Uploaded Files", type="primary")

            if feed_up is not None or run_up:
                if feed_up is None:
                    st.warning("Please attach a Bank Feed JSON file (you can download the sample above).")
                    result = pipe.assess_demo_borrower(
                        st.session_state["active_archetype"], prefer_live_gemini=False
                    )
                else:
                    feed_dict = json.loads(feed_up.getvalue().decode("utf-8"))
                    ps_bytes = payslip_up.getvalue() if payslip_up is not None else None
                    ps_name = payslip_up.name if payslip_up is not None else "payslip.png"
                    result = pipe.assess_custom_upload(
                        application_payload={
                            "application_id": "APP-CUSTOM-UPLOAD",
                            "age_years": 31,
                            "employment_tenure_months": 24,
                            "declared_monthly_net_income_inr": float(u_inc),
                            "declared_existing_emi_inr": float(u_emi),
                            "requested_loan_amount_inr": float(u_loan),
                            "requested_tenure_months": int(u_ten),
                            "prior_delinquencies_12m": 0,
                        },
                        bank_feed_payload=feed_dict,
                        payslip_bytes=ps_bytes,
                        payslip_filename=ps_name,
                        prefer_live_gemini=active_live,
                        api_key=effective_key,
                    )
            else:
                result = pipe.assess_demo_borrower(
                    st.session_state["active_archetype"], prefer_live_gemini=False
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
