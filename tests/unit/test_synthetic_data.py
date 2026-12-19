"""Unit tests for Phase 1 synthetic loan book and 3 canonical borrower fixtures."""

from __future__ import annotations

import json
from pathlib import Path

from tracepd.pd_model.synthetic_data import (
    MODEL_FEATURES,
    generate_canonical_borrowers,
    generate_historical_loan_book,
)


def test_historical_loan_book_distributions_and_monotonicity() -> None:
    df = generate_historical_loan_book(n_samples=2000, random_seed=42)
    assert len(df) == 2000
    assert set(MODEL_FEATURES).issubset(df.columns)
    assert set(df["split"].unique()) == {"train", "calibration", "test"}

    # Portfolio default rate in realistic unsecured retail range (4% - 12%)
    default_rate = float(df["default_12m"].mean())
    assert 0.04 <= default_rate <= 0.12

    # Higher FOIR half must exhibit higher default rate than lower FOIR half
    median_foir = df["effective_foir"].median()
    low_foir_bad = df.loc[df["effective_foir"] <= median_foir, "default_12m"].mean()
    high_foir_bad = df.loc[df["effective_foir"] > median_foir, "default_12m"].mean()
    assert high_foir_bad > low_foir_bad


def test_canonical_borrower_bundles_complete(tmp_path: Path) -> None:
    bundles = generate_canonical_borrowers(tmp_path)
    assert set(bundles.keys()) == {
        "prime_borrower",
        "hidden_obligations",
        "insufficient_evidence",
    }

    for archetype, folder in bundles.items():
        assert (folder / "payslip.png").exists(), f"Missing PNG for {archetype}"
        assert (folder / "payslip.pdf").exists(), f"Missing PDF for {archetype}"
        assert (folder / "application.json").exists()
        assert (folder / "bank_feed.json").exists()

        feed = json.loads((folder / "bank_feed.json").read_text(encoding="utf-8"))
        assert len(feed["transactions"]) >= 3

    insuff_feed = json.loads(
        (bundles["insufficient_evidence"] / "bank_feed.json").read_text(encoding="utf-8")
    )
    assert insuff_feed["statement_months"] < 3.0
