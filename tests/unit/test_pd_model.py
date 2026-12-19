"""Unit tests for Phase 2 Statistical PD Engine (WOE/IV, calibration, metrics)."""

from __future__ import annotations

import numpy as np

from tracepd.pd_model.scorecard import TracePDScorecard
from tracepd.pd_model.synthetic_data import generate_historical_loan_book


def test_woe_monotonicity_and_positive_scorecard_signs() -> None:
    df = generate_historical_loan_book(n_samples=5000, random_seed=42)
    train_df = df[df["split"] == "train"].reset_index(drop=True)
    cal_df = df[df["split"] == "calibration"].reset_index(drop=True)
    test_df = df[df["split"] == "test"].reset_index(drop=True)

    sc = TracePDScorecard()
    sc.fit_and_calibrate(train_df, cal_df)

    # Every selected feature must have monotonic WOE across bins & positive logistic weight
    for feat in sc.features_:
        spec = sc.binner.specs_[feat]
        diffs = np.diff(spec.woe_values)
        if spec.direction == "increasing":
            assert np.all(diffs >= -1e-6), f"Non-monotonic increasing WOE for {feat}"
        else:
            assert np.all(diffs <= 1e-6), f"Non-monotonic decreasing WOE for {feat}"

    assert np.all(sc.logreg.coef_[0] > 0.0), "WOE sign convention guarantees positive logreg weights"

    # Validate strong discrimination & tight calibration on unseen holdout test set
    test_probs = sc.predict_proba_batch(test_df)
    assert np.all((test_probs > 0.0) & (test_probs < 1.0))

    from tracepd.pd_model.evaluate import evaluate_pd_predictions

    metrics = evaluate_pd_predictions(test_df["default_12m"], test_probs)
    assert metrics["roc_auc"] >= 0.72
    assert metrics["ks_statistic"] >= 0.32
    assert metrics["brier_score"] <= 0.08
    # Mean predicted PD on holdout within 2 percentage points of observed default rate
    assert abs(metrics["mean_predicted_pd"] - metrics["observed_default_rate"]) <= 0.02


def test_prime_vs_hidden_obligations_pd_rank_ordering() -> None:
    df = generate_historical_loan_book(n_samples=5000, random_seed=42)
    sc = TracePDScorecard().fit_and_calibrate(
        df[df["split"] == "train"], df[df["split"] == "calibration"]
    )

    prime_res = sc.score_applicant(
        {
            "age_years": 33,
            "employment_tenure_months": 48,
            "prior_delinquencies_12m": 0,
            "effective_foir": 0.2139,
            "undisclosed_emi_ratio": 0.0,
            "income_stability_cv": 0.02,
            "min_balance_buffer_ratio": 0.9176,
        }
    )
    hidden_res = sc.score_applicant(
        {
            "age_years": 29,
            "employment_tenure_months": 18,
            "prior_delinquencies_12m": 0,
            "effective_foir": 0.6045,
            "undisclosed_emi_ratio": 0.2667,
            "income_stability_cv": 0.02,
            "min_balance_buffer_ratio": 0.0411,
        }
    )

    assert prime_res.calibrated_pd < 0.06
    assert prime_res.risk_band == "LOW"
    assert hidden_res.calibrated_pd > prime_res.calibrated_pd * 3.0
    assert hidden_res.risk_band in ("MEDIUM", "HIGH")


def test_woe_nan_inputs_map_to_neutral_zero() -> None:
    df = generate_historical_loan_book(n_samples=2000, random_seed=42)
    sc = TracePDScorecard().fit_and_calibrate(
        df[df["split"] == "train"], df[df["split"] == "calibration"]
    )
    import pandas as pd

    nan_row = pd.DataFrame([{f: float("nan") for f in sc.features_}])
    woe_out = sc.binner.transform(nan_row, sc.features_)
    assert np.all(woe_out.to_numpy() == 0.0)
