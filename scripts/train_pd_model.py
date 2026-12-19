"""Train, calibrate, and export TracePD's Statistical PD Scorecard & model card."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from tracepd.pd_model.scorecard import TracePDScorecard
from tracepd.pd_model.synthetic_data import build_all_synthetic_assets


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    csv_path = repo_root / "data" / "synthetic" / "training" / "loan_book.csv"
    if not csv_path.exists():
        build_all_synthetic_assets(repo_root)

    df = pd.read_csv(csv_path)
    train_df = df[df["split"] == "train"].reset_index(drop=True)
    cal_df = df[df["split"] == "calibration"].reset_index(drop=True)
    test_df = df[df["split"] == "test"].reset_index(drop=True)

    scorecard = TracePDScorecard()
    scorecard.fit_and_calibrate(train_df, cal_df)
    card = scorecard.export_artifacts(
        repo_root / "models",
        train_df=train_df,
        cal_df=cal_df,
        test_df=test_df,
    )

    test_metrics = card["metrics"]["test"]
    summary = {
        "selected_features": card["selected_features"],
        "logistic_coefficients": card["logistic_coefficients"],
        "iv_table": [{r["feature"]: r["iv"]} for r in card["iv_summary"]],
        "holdout_test_metrics": {
            "roc_auc": test_metrics["roc_auc"],
            "gini": test_metrics["gini"],
            "ks_statistic": test_metrics["ks_statistic"],
            "brier_score": test_metrics["brier_score"],
            "mean_predicted_pd": test_metrics["mean_predicted_pd"],
            "observed_default_rate": test_metrics["observed_default_rate"],
            "mean_decile_calibration_gap": test_metrics["mean_decile_calibration_gap"],
            "calibration_by_risk_band": test_metrics["calibration_by_risk_band"],
        },
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
