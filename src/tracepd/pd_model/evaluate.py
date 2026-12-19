"""Standard retail credit risk validation metrics (AUC, Gini, KS, Brier, Calibration)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.metrics import brier_score_loss, roc_auc_score


def compute_ks_statistic(y_true: np.ndarray, y_prob: np.ndarray) -> float:
    """Two-sample Kolmogorov-Smirnov separation between default and non-default scores."""
    order = np.argsort(y_prob)
    y_sorted = y_true[order]
    total_bads = max(float(np.sum(y_sorted == 1)), 1.0)
    total_goods = max(float(np.sum(y_sorted == 0)), 1.0)
    cum_bads = np.cumsum(y_sorted == 1) / total_bads
    cum_goods = np.cumsum(y_sorted == 0) / total_goods
    return float(np.max(np.abs(cum_bads - cum_goods)))


def evaluate_pd_predictions(
    y_true: np.ndarray | pd.Series,
    y_prob: np.ndarray | pd.Series,
    *,
    low_max_pd: float = 0.06,
    medium_max_pd: float = 0.12,
) -> dict[str, Any]:
    """Compute ROC-AUC, Gini, KS, Brier score, decile table, and risk-band calibration."""
    yt = np.asarray(y_true, dtype=int)
    yp = np.asarray(y_prob, dtype=float)

    auc = float(roc_auc_score(yt, yp))
    gini = 2.0 * auc - 1.0
    ks = compute_ks_statistic(yt, yp)
    brier = float(brier_score_loss(yt, yp))

    eval_df = pd.DataFrame({"y_true": yt, "y_prob": yp})
    # Banking convention: Decile 1 = Highest Predicted PD (top 10% risk), Decile 10 = Lowest PD
    asc_decile = pd.qcut(eval_df["y_prob"].rank(method="first"), q=10, labels=False) + 1
    eval_df["risk_decile"] = 11 - asc_decile

    total_bads = max(int(np.sum(yt == 1)), 1)
    total_goods = max(int(np.sum(yt == 0)), 1)
    overall_bad_rate = max(float(np.mean(yt)), 1e-9)

    deciles: list[dict[str, Any]] = []
    abs_gaps: list[float] = []
    cum_bads = 0
    cum_goods = 0

    for dec, grp in eval_df.groupby("risk_decile", observed=True):
        n_grp = len(grp)
        bads = int(grp["y_true"].sum())
        goods = n_grp - bads
        cum_bads += bads
        cum_goods += goods

        mean_pred = float(grp["y_prob"].mean())
        obs_rate = float(grp["y_true"].mean())
        cum_bad_pct = cum_bads / total_bads
        cum_good_pct = cum_goods / total_goods
        decile_ks = abs(cum_bad_pct - cum_good_pct)
        lift = obs_rate / overall_bad_rate

        abs_gaps.append(abs(mean_pred - obs_rate))
        deciles.append(
            {
                "risk_decile": int(dec),  # type: ignore[arg-type]
                "count": n_grp,
                "min_pd": round(float(grp["y_prob"].min()), 5),
                "max_pd": round(float(grp["y_prob"].max()), 5),
                "mean_predicted_pd": round(mean_pred, 5),
                "observed_default_rate": round(obs_rate, 5),
                "bads": bads,
                "goods": goods,
                "cum_bad_capture_pct": round(cum_bad_pct, 4),
                "cum_good_pct": round(cum_good_pct, 4),
                "decile_ks": round(decile_ks, 4),
                "lift": round(lift, 3),
            }
        )

    eval_df["risk_band"] = np.where(
        eval_df["y_prob"] <= low_max_pd,
        "LOW",
        np.where(eval_df["y_prob"] <= medium_max_pd, "MEDIUM", "HIGH"),
    )
    band_rows: list[dict[str, Any]] = []
    for band in ("LOW", "MEDIUM", "HIGH"):
        grp = eval_df[eval_df["risk_band"] == band]
        if len(grp) == 0:
            continue
        band_rows.append(
            {
                "risk_band": band,
                "count": len(grp),
                "mean_predicted_pd": round(float(grp["y_prob"].mean()), 5),
                "observed_default_rate": round(float(grp["y_true"].mean()), 5),
            }
        )

    return {
        "n_samples": len(yt),
        "mean_predicted_pd": round(float(np.mean(yp)), 5),
        "observed_default_rate": round(float(np.mean(yt)), 5),
        "roc_auc": round(auc, 5),
        "gini": round(gini, 5),
        "ks_statistic": round(ks, 5),
        "brier_score": round(brier, 5),
        "mean_decile_calibration_gap": round(float(np.mean(abs_gaps)), 5),
        "calibration_by_risk_band": band_rows,
        "decile_calibration_table": deciles,
    }
