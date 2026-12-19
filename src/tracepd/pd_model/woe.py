"""Monotonic Weight of Evidence (WOE) and Information Value (IV) transformer.

Sign convention (aligned with P(default = 1)):
    WOE_i = ln( %Bad_i / %Good_i )
Bins with higher-than-average default rates have positive WOE (> 0), so
LogisticRegression coefficients remain strictly positive and intuitive:
positive `coef * WOE` increases default log-odds; negative decreases risk.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
import pandas as pd
from scipy.stats import spearmanr


@dataclass
class FeatureBinSpec:
    feature: str
    direction: Literal["increasing", "decreasing"]
    edges: list[float]  # [-inf, c1, ..., ck, +inf]
    woe_values: list[float]
    bad_rates: list[float]
    bin_counts: list[int]
    iv: float
    iv_flag: Literal["weak", "selected", "suspicious_leakage"]


class MonotonicWOEBinner:
    """Fits monotonic bad-rate numeric bins and computes smoothed WOE & IV."""

    def __init__(
        self,
        max_bins: int = 6,
        min_bin_pct: float = 0.05,
        smoothing: float = 0.5,
        min_iv: float = 0.02,
        leakage_iv_cutoff: float = 0.50,
    ) -> None:
        self.max_bins = max_bins
        self.min_bin_pct = min_bin_pct
        self.smoothing = smoothing
        self.min_iv = min_iv
        self.leakage_iv_cutoff = leakage_iv_cutoff
        self.specs_: dict[str, FeatureBinSpec] = {}
        self.selected_features_: list[str] = []

    def fit(self, X: pd.DataFrame, y: pd.Series | np.ndarray) -> MonotonicWOEBinner:
        y_arr = np.asarray(y, dtype=int)
        n_rows = len(y_arr)
        min_count = max(int(np.ceil(self.min_bin_pct * n_rows)), 10)

        self.specs_ = {}
        for col in X.columns:
            x_arr = np.asarray(X[col], dtype=float)
            spec = self._fit_single_feature(col, x_arr, y_arr, min_count=min_count)
            self.specs_[col] = spec

        self.selected_features_ = [
            col for col, spec in self.specs_.items() if spec.iv >= self.min_iv
        ]
        return self

    def _fit_single_feature(
        self,
        feature: str,
        x: np.ndarray,
        y: np.ndarray,
        min_count: int,
    ) -> FeatureBinSpec:
        finite_mask = np.isfinite(x)
        x_clean = x[finite_mask]
        y_clean = y[finite_mask]
        if len(x_clean) == 0:
            return FeatureBinSpec(
                feature=feature,
                direction="increasing",
                edges=[-np.inf, np.inf],
                woe_values=[0.0],
                bad_rates=[0.0],
                bin_counts=[0],
                iv=0.0,
                iv_flag="weak",
            )

        corr, _ = spearmanr(x_clean, y_clean)
        direction: Literal["increasing", "decreasing"] = (
            "increasing" if (np.isnan(corr) or corr >= 0.0) else "decreasing"
        )

        # Initial quantile interior cutpoints on finite observations
        quantiles = np.linspace(0.0, 1.0, self.max_bins + 1)[1:-1]
        interior = np.unique(np.nanquantile(x_clean, quantiles))
        interior = interior[np.isfinite(interior)]
        edges = np.concatenate(([-np.inf], interior, [np.inf]))

        # Step 1: Merge under-populated bins
        while len(edges) > 2:
            counts, _, _ = self._bin_stats(x_clean, y_clean, edges)
            small_indices = np.where(counts < min_count)[0]
            if len(small_indices) == 0:
                break
            idx = int(small_indices[0])
            remove_edge_idx = idx + 1 if idx < len(counts) - 1 else idx
            edges = np.delete(edges, remove_edge_idx)

        # Step 2: Merge adjacent bins until bad rates are strictly/weakly monotonic
        while len(edges) > 2:
            counts, bads, _ = self._bin_stats(x_clean, y_clean, edges)
            rates = (bads + self.smoothing) / (counts + 2.0 * self.smoothing)
            if direction == "increasing":
                violations = np.where(np.diff(rates) < -1e-9)[0]
            else:
                violations = np.where(np.diff(rates) > 1e-9)[0]

            if len(violations) == 0:
                break
            edges = np.delete(edges, int(violations[0]) + 1)

        counts, bads, goods = self._bin_stats(x_clean, y_clean, edges)
        n_bins = len(counts)
        total_bads = float(np.sum(bads))
        total_goods = float(np.sum(goods))

        dist_bad = (bads + self.smoothing) / (total_bads + self.smoothing * n_bins)
        dist_good = (goods + self.smoothing) / (total_goods + self.smoothing * n_bins)
        woe = np.log(dist_bad / dist_good)
        iv = float(np.sum((dist_bad - dist_good) * woe))
        bad_rates = (bads / np.maximum(counts, 1)).tolist()

        if iv < self.min_iv:
            iv_flag: Literal["weak", "selected", "suspicious_leakage"] = "weak"
        elif iv > self.leakage_iv_cutoff:
            iv_flag = "suspicious_leakage"
        else:
            iv_flag = "selected"

        return FeatureBinSpec(
            feature=feature,
            direction=direction,
            edges=[float(e) for e in edges],
            woe_values=[round(float(w), 6) for w in woe],
            bad_rates=[round(float(r), 6) for r in bad_rates],
            bin_counts=[int(c) for c in counts],
            iv=round(iv, 6),
            iv_flag=iv_flag,
        )

    @staticmethod
    def _bin_stats(
        x: np.ndarray, y: np.ndarray, edges: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        n_bins = len(edges) - 1
        bin_idx = np.clip(np.digitize(x, edges[1:-1], right=True), 0, n_bins - 1)
        counts = np.bincount(bin_idx, minlength=n_bins)
        bads = np.bincount(bin_idx, weights=y, minlength=n_bins)
        goods = counts - bads
        return counts, bads, goods

    def transform(self, X: pd.DataFrame, features: list[str] | None = None) -> pd.DataFrame:
        cols = features if features is not None else list(self.specs_.keys())
        out: dict[str, np.ndarray] = {}
        for col in cols:
            spec = self.specs_[col]
            x_arr = np.asarray(X[col], dtype=float)
            edges = np.asarray(spec.edges, dtype=float)
            woe_arr = np.asarray(spec.woe_values, dtype=float)
            finite = np.isfinite(x_arr)
            safe_x = np.where(finite, x_arr, 0.0)
            idx = np.clip(np.digitize(safe_x, edges[1:-1], right=True), 0, len(woe_arr) - 1)
            # Assign neutral portfolio-average WOE (0.0) to missing / non-finite inputs
            out[col] = np.where(finite, woe_arr[idx], 0.0)
        return pd.DataFrame(out, index=X.index)

    def iv_summary(self) -> list[dict[str, object]]:
        rows = [
            {
                "feature": spec.feature,
                "iv": spec.iv,
                "iv_flag": spec.iv_flag,
                "direction": spec.direction,
                "n_bins": len(spec.woe_values),
                "bad_rates": spec.bad_rates,
                "woe_values": spec.woe_values,
            }
            for spec in self.specs_.values()
        ]
        return sorted(rows, key=lambda r: float(r["iv"]), reverse=True)  # type: ignore[arg-type]
