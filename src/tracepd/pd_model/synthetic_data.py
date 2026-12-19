"""Synthetic retail credit cohort & canonical demo borrower fixture generator.

Generates:
1. A 5,000-row historical retail personal loan dataset (`loan_book.csv`) with
   economically monotonic cash-flow + application risk drivers for training,
   calibrating, and validating the Statistical PD Engine.
2. Three canonical end-to-end demo borrower bundles (`prime_borrower`,
   `hidden_obligations`, `insufficient_evidence`) with real PNG/PDF payslips,
   multi-month bank feed JSONs (including synthetic PII to test pre-AI scrubbing),
   and application feature JSONs.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFilter

MODEL_FEATURES: list[str] = [
    "age_years",
    "employment_tenure_months",
    "prior_delinquencies_12m",
    "effective_foir",
    "undisclosed_emi_ratio",
    "income_stability_cv",
    "min_balance_buffer_ratio",
]


def generate_historical_loan_book(
    n_samples: int = 5000,
    random_seed: int = 42,
) -> pd.DataFrame:
    """Generate a realistic retail personal-loan cohort with train/cal/test splits."""
    rng = np.random.default_rng(random_seed)

    age_years = np.clip(rng.normal(loc=34.0, scale=8.5, size=n_samples), 21, 64).round().astype(int)
    employment_tenure_months = (
        np.clip(rng.lognormal(mean=3.35, sigma=0.82, size=n_samples), 3, 180).round().astype(int)
    )
    prior_delinquencies_12m = np.clip(rng.poisson(lam=0.22, size=n_samples), 0, 4).astype(int)

    # ~35% of applicants carry undisclosed recurring BNPL/NBFC obligations in bank feeds
    has_undisclosed = rng.uniform(0.0, 1.0, size=n_samples) < 0.35
    undisclosed_emi_ratio = np.where(
        has_undisclosed,
        np.clip(rng.beta(a=2.0, b=6.5, size=n_samples) * 0.42, 0.02, 0.38),
        0.0,
    ).round(4)

    base_foir = rng.normal(loc=0.33, scale=0.11, size=n_samples)
    effective_foir = np.clip(base_foir + 0.70 * undisclosed_emi_ratio, 0.10, 0.85).round(4)

    income_stability_cv = np.clip(
        rng.lognormal(mean=-2.65, sigma=0.58, size=n_samples), 0.01, 0.45
    ).round(4)

    # Higher leverage tends to erode end-of-month liquidity buffer
    raw_buffer = rng.exponential(scale=0.26, size=n_samples) * np.clip(
        1.18 - 0.90 * effective_foir, 0.25, 1.15
    )
    min_balance_buffer_ratio = np.clip(raw_buffer, 0.005, 1.20).round(4)

    # Economically monotonic latent log-odds of 12-month default (~7.0% portfolio default rate)
    log_odds = (
        -2.30
        + 3.60 * (effective_foir - 0.35)
        + 3.30 * undisclosed_emi_ratio
        + 0.68 * prior_delinquencies_12m
        + 2.50 * (income_stability_cv - 0.08)
        - 2.25 * min_balance_buffer_ratio
        - 0.012 * np.minimum(employment_tenure_months, 96)
        - 0.016 * (age_years - 34.0)
    )
    true_pd = 1.0 / (1.0 + np.exp(-log_odds))
    default_12m = rng.binomial(n=1, p=true_pd, size=n_samples).astype(int)

    # Deterministic 60% train / 20% calibration / 20% test split
    u = rng.uniform(0.0, 1.0, size=n_samples)
    split = np.where(u < 0.60, "train", np.where(u < 0.80, "calibration", "test"))

    df = pd.DataFrame(
        {
            "loan_id": [f"HIST-{i:05d}" for i in range(1, n_samples + 1)],
            "split": split,
            "age_years": age_years,
            "employment_tenure_months": employment_tenure_months,
            "prior_delinquencies_12m": prior_delinquencies_12m,
            "effective_foir": effective_foir,
            "undisclosed_emi_ratio": undisclosed_emi_ratio,
            "income_stability_cv": income_stability_cv,
            "min_balance_buffer_ratio": min_balance_buffer_ratio,
            "true_latent_pd": true_pd.round(6),
            "default_12m": default_12m,
        }
    )
    return df


def _render_payslip_documents(
    out_dir: Path,
    *,
    employer: str,
    employee_name: str,
    emp_id: str,
    pan: str,
    bank_acct: str,
    pay_period: str,
    basic_inr: int,
    hra_inr: int,
    special_allowance_inr: int,
    pf_deduction_inr: int,
    tax_deduction_inr: int,
    net_pay_inr: int,
    degrade_blur: bool = False,
) -> tuple[Path, Path, str]:
    """Render both PNG and PDF payslip files plus raw text representation."""
    out_dir.mkdir(parents=True, exist_ok=True)
    gross_inr = basic_inr + hra_inr + special_allowance_inr
    total_ded_inr = pf_deduction_inr + tax_deduction_inr

    lines = [
        f"{employer} — MONTHLY SALARY SLIP",
        f"Pay Period: {pay_period}",
        "-" * 62,
        f"Employee Name : {employee_name}      Employee ID : {emp_id}",
        f"PAN           : {pan}          Bank A/C    : {bank_acct}",
        "-" * 62,
        "EARNINGS (INR)                        DEDUCTIONS (INR)",
        f"Basic Salary      : {basic_inr:>10,d}        Provident Fund : {pf_deduction_inr:>8,d}",
        f"House Rent Allow. : {hra_inr:>10,d}        Prof. / TDS Tax: {tax_deduction_inr:>8,d}",
        f"Special Allowance : {special_allowance_inr:>10,d}",
        "-" * 62,
        f"Gross Earnings    : {gross_inr:>10,d}        Total Deduct.  : {total_ded_inr:>8,d}",
        "=" * 62,
        f"NET SALARY PAYABLE (INR): {net_pay_inr:,d}",
        "=" * 62,
    ]

    img = Image.new("RGB", (900, 560), color=(252, 252, 250))
    draw = ImageDraw.Draw(img)
    draw.rectangle([(24, 20), (876, 540)], outline=(40, 55, 80), width=2)

    y = 44
    for idx, line in enumerate(lines):
        fill = (20, 30, 50) if not degrade_blur else (155, 158, 162)
        draw.text((48, y), line, fill=fill)
        y += 31 if idx in (0, 1, 12, 13) else 28

    if degrade_blur:
        # Simulate severe camera shake + glare/cutoff over net pay lines so salary is unreadable
        draw.rectangle([(40, 330), (860, 520)], fill=(244, 244, 242))
        img = img.filter(ImageFilter.GaussianBlur(radius=5.5))
        raw_text = (
            f"{employer} SALARY SLIP\nEmployee ID: {emp_id} PAN: {pan}\n"
            "[ILLEGIBLE / BLURRED SCAN — EARNINGS AND NET PAY UNREADABLE]"
        )
    else:
        raw_text = "\n".join(lines)

    png_path = out_dir / "payslip.png"
    pdf_path = out_dir / "payslip.pdf"
    img.save(png_path, format="PNG")
    img.save(pdf_path, format="PDF", resolution=150.0)
    (out_dir / "payslip_ocr_text.txt").write_text(raw_text, encoding="utf-8")
    return png_path, pdf_path, raw_text


def generate_canonical_borrowers(base_dir: Path) -> dict[str, Path]:
    """Create the 3 canonical borrower bundles with payslips, bank feeds, and app JSON."""
    base_dir.mkdir(parents=True, exist_ok=True)
    bundles: dict[str, Path] = {}

    # ------------------------------------------------------------------
    # 1. Prime Borrower: Clean salary match, low FOIR, zero hidden EMIs
    # ------------------------------------------------------------------
    prime_dir = base_dir / "prime_borrower"
    _render_payslip_documents(
        prime_dir,
        employer="AstraCore Technologies Pvt Ltd",
        employee_name="Aarav Kulkarni",
        emp_id="EMP-40821",
        pan="ABCDE1234F",
        bank_acct="004201558921",
        pay_period="November 2026",
        basic_inr=50000,
        hra_inr=22000,
        special_allowance_inr=21500,
        pf_deduction_inr=4500,
        tax_deduction_inr=4000,
        net_pay_inr=85000,
        degrade_blur=False,
    )
    prime_app: dict[str, Any] = {
        "application_id": "APP-PRIME-001",
        "archetype": "prime_borrower",
        "applicant_contact": {
            "full_name": "Aarav Kulkarni",
            "pan": "ABCDE1234F",
            "aadhaar": "4829 1938 7742",
            "phone": "+91-9876543210",
            "email": "aarav.kulkarni@example.com",
        },
        "features": {
            "application_id": "APP-PRIME-001",
            "age_years": 33,
            "employment_tenure_months": 48,
            "declared_monthly_net_income_inr": 85000.0,
            "declared_existing_emi_inr": 8000.0,
            "requested_loan_amount_inr": 300000.0,
            "requested_tenure_months": 36,
            "prior_delinquencies_12m": 0,
        },
    }
    prime_txns = [
        {"txn_id": "TXN-PR-101", "date": "2026-09-01", "narration": "NEFT/HDFC0001234/SALARY SEP/ASTRACORE TECH/AC 004201558921", "amount_inr": 85000.0, "direction": "CREDIT", "balance_after_inr": 124500.0},
        {"txn_id": "TXN-PR-102", "date": "2026-09-05", "narration": "ACH-DR-HDFC AUTO LOAN EMI-AC 004201558921", "amount_inr": 8000.0, "direction": "DEBIT", "balance_after_inr": 116500.0},
        {"txn_id": "TXN-PR-103", "date": "2026-09-14", "narration": "UPI/9876543210@okaxis/RENT AND GROCERIES", "amount_inr": 32000.0, "direction": "DEBIT", "balance_after_inr": 84500.0},
        {"txn_id": "TXN-PR-104", "date": "2026-09-25", "narration": "POS DEBIT UTILITY & ELECTRICITY BILL", "amount_inr": 6500.0, "direction": "DEBIT", "balance_after_inr": 78000.0},
        {"txn_id": "TXN-PR-201", "date": "2026-10-01", "narration": "NEFT/HDFC0001234/SALARY OCT/ASTRACORE TECH/AC 004201558921", "amount_inr": 85000.0, "direction": "CREDIT", "balance_after_inr": 163000.0},
        {"txn_id": "TXN-PR-202", "date": "2026-10-05", "narration": "ACH-DR-HDFC AUTO LOAN EMI-AC 004201558921", "amount_inr": 8000.0, "direction": "DEBIT", "balance_after_inr": 155000.0},
        {"txn_id": "TXN-PR-203", "date": "2026-10-15", "narration": "UPI/9876543210@okaxis/HOUSEHOLD LIVING EXP", "amount_inr": 35000.0, "direction": "DEBIT", "balance_after_inr": 120000.0},
        {"txn_id": "TXN-PR-301", "date": "2026-11-01", "narration": "NEFT/HDFC0001234/SALARY NOV/ASTRACORE TECH/AC 004201558921", "amount_inr": 85000.0, "direction": "CREDIT", "balance_after_inr": 205000.0},
        {"txn_id": "TXN-PR-302", "date": "2026-11-05", "narration": "ACH-DR-HDFC AUTO LOAN EMI-AC 004201558921", "amount_inr": 8000.0, "direction": "DEBIT", "balance_after_inr": 197000.0},
        {"txn_id": "TXN-PR-303", "date": "2026-11-18", "narration": "UPI/9876543210@okaxis/RENT AND LIVING", "amount_inr": 34000.0, "direction": "DEBIT", "balance_after_inr": 163000.0},
        {"txn_id": "TXN-PR-304", "date": "2026-11-28", "narration": "SIP MUTUAL FUND INVESTMENT", "amount_inr": 10000.0, "direction": "DEBIT", "balance_after_inr": 153000.0},
    ]
    (prime_dir / "application.json").write_text(json.dumps(prime_app, indent=2), encoding="utf-8")
    (prime_dir / "bank_feed.json").write_text(
        json.dumps({"account_holder_pan": "ABCDE1234F", "account_number": "004201558921", "ifsc": "HDFC0001234", "statement_months": 3.0, "transactions": prime_txns}, indent=2),
        encoding="utf-8",
    )
    bundles["prime_borrower"] = prime_dir

    # ------------------------------------------------------------------
    # 2. Hidden Obligations Borrower: Undisclosed NBFC + BNPL EMIs in bank feed
    # ------------------------------------------------------------------
    hidden_dir = base_dir / "hidden_obligations"
    _render_payslip_documents(
        hidden_dir,
        employer="MetroGrid Logistics India Ltd",
        employee_name="Rohan Deshmukh",
        emp_id="EMP-91204",
        pan="PQRSX6789Z",
        bank_acct="009988776655",
        pay_period="November 2026",
        basic_inr=36000,
        hra_inr=15000,
        special_allowance_inr=14500,
        pf_deduction_inr=3200,
        tax_deduction_inr=2300,
        net_pay_inr=60000,
        degrade_blur=False,
    )
    hidden_app: dict[str, Any] = {
        "application_id": "APP-HIDDEN-002",
        "archetype": "hidden_obligations",
        "applicant_contact": {
            "full_name": "Rohan Deshmukh",
            "pan": "PQRSX6789Z",
            "aadhaar": "6612 8834 9012",
            "phone": "+91-9123456789",
            "email": "rohan.deshmukh@example.com",
        },
        "features": {
            "application_id": "APP-HIDDEN-002",
            "age_years": 29,
            "employment_tenure_months": 18,
            "declared_monthly_net_income_inr": 60000.0,
            "declared_existing_emi_inr": 5000.0,
            "requested_loan_amount_inr": 450000.0,
            "requested_tenure_months": 36,
            "prior_delinquencies_12m": 0,
        },
    }
    hidden_txns = [
        {"txn_id": "TXN-HO-101", "date": "2026-09-01", "narration": "NEFT/ICIC0004321/SALARY SEP/METROGRID LOGISTICS/AC 009988776655", "amount_inr": 60000.0, "direction": "CREDIT", "balance_after_inr": 63200.0},
        {"txn_id": "TXN-HO-102", "date": "2026-09-03", "narration": "ACH-DR-BAJAJ TWO WHEELER DECLARED EMI", "amount_inr": 5000.0, "direction": "DEBIT", "balance_after_inr": 58200.0},
        {"txn_id": "TXN-HO-104", "date": "2026-09-05", "narration": "NACH-DR-QUICKFIN NBFC PERSONAL LOAN EMI-998812", "amount_inr": 9500.0, "direction": "DEBIT", "balance_after_inr": 48700.0},
        {"txn_id": "TXN-HO-109", "date": "2026-09-12", "narration": "AUTOPAY-SNAPMINT BNPL EMI INSTALLMENT", "amount_inr": 6500.0, "direction": "DEBIT", "balance_after_inr": 42200.0},
        {"txn_id": "TXN-HO-115", "date": "2026-09-24", "narration": "UPI/9123456789@ybl/RENT AND HOUSEHOLD", "amount_inr": 39500.0, "direction": "DEBIT", "balance_after_inr": 2700.0},
        {"txn_id": "TXN-HO-201", "date": "2026-10-01", "narration": "NEFT/ICIC0004321/SALARY OCT/METROGRID LOGISTICS/AC 009988776655", "amount_inr": 60000.0, "direction": "CREDIT", "balance_after_inr": 62700.0},
        {"txn_id": "TXN-HO-202", "date": "2026-10-03", "narration": "ACH-DR-BAJAJ TWO WHEELER DECLARED EMI", "amount_inr": 5000.0, "direction": "DEBIT", "balance_after_inr": 57700.0},
        {"txn_id": "TXN-HO-204", "date": "2026-10-05", "narration": "NACH-DR-QUICKFIN NBFC PERSONAL LOAN EMI-998812", "amount_inr": 9500.0, "direction": "DEBIT", "balance_after_inr": 48200.0},
        {"txn_id": "TXN-HO-209", "date": "2026-10-12", "narration": "AUTOPAY-SNAPMINT BNPL EMI INSTALLMENT", "amount_inr": 6500.0, "direction": "DEBIT", "balance_after_inr": 41700.0},
        {"txn_id": "TXN-HO-215", "date": "2026-10-26", "narration": "UPI/9123456789@ybl/RENT AND BILLS", "amount_inr": 39300.0, "direction": "DEBIT", "balance_after_inr": 2400.0},
        {"txn_id": "TXN-HO-301", "date": "2026-11-01", "narration": "NEFT/ICIC0004321/SALARY NOV/METROGRID LOGISTICS/AC 009988776655", "amount_inr": 60000.0, "direction": "CREDIT", "balance_after_inr": 62400.0},
        {"txn_id": "TXN-HO-302", "date": "2026-11-03", "narration": "ACH-DR-BAJAJ TWO WHEELER DECLARED EMI", "amount_inr": 5000.0, "direction": "DEBIT", "balance_after_inr": 57400.0},
        {"txn_id": "TXN-HO-304", "date": "2026-11-05", "narration": "NACH-DR-QUICKFIN NBFC PERSONAL LOAN EMI-998812", "amount_inr": 9500.0, "direction": "DEBIT", "balance_after_inr": 47900.0},
        {"txn_id": "TXN-HO-309", "date": "2026-11-12", "narration": "AUTOPAY-SNAPMINT BNPL EMI INSTALLMENT", "amount_inr": 6500.0, "direction": "DEBIT", "balance_after_inr": 41400.0},
        {"txn_id": "TXN-HO-315", "date": "2026-11-27", "narration": "UPI/9123456789@ybl/MONTHLY EXPENSES", "amount_inr": 39100.0, "direction": "DEBIT", "balance_after_inr": 2300.0},
    ]
    (hidden_dir / "application.json").write_text(json.dumps(hidden_app, indent=2), encoding="utf-8")
    (hidden_dir / "bank_feed.json").write_text(
        json.dumps({"account_holder_pan": "PQRSX6789Z", "account_number": "009988776655", "ifsc": "ICIC0004321", "statement_months": 3.0, "transactions": hidden_txns}, indent=2),
        encoding="utf-8",
    )
    bundles["hidden_obligations"] = hidden_dir

    # ------------------------------------------------------------------
    # 3. Insufficient Evidence Borrower: Unreadable payslip + thin (<3m) bank feed
    # ------------------------------------------------------------------
    insuff_dir = base_dir / "insufficient_evidence"
    _render_payslip_documents(
        insuff_dir,
        employer="Zenith Retail Services",
        employee_name="Meera Nair",
        emp_id="EMP-11052",
        pan="LMNOP4321K",
        bank_acct="001122334455",
        pay_period="November 2026",
        basic_inr=28000,
        hra_inr=10000,
        special_allowance_inr=9000,
        pf_deduction_inr=2000,
        tax_deduction_inr=1000,
        net_pay_inr=44000,
        degrade_blur=True,
    )
    insuff_app: dict[str, Any] = {
        "application_id": "APP-INSUFF-003",
        "archetype": "insufficient_evidence",
        "applicant_contact": {
            "full_name": "Meera Nair",
            "pan": "LMNOP4321K",
            "aadhaar": "7731 5520 1198",
            "phone": "+91-9988776655",
            "email": "meera.nair@example.com",
        },
        "features": {
            "application_id": "APP-INSUFF-003",
            "age_years": 27,
            "employment_tenure_months": 14,
            "declared_monthly_net_income_inr": 44000.0,
            "declared_existing_emi_inr": 0.0,
            "requested_loan_amount_inr": 200000.0,
            "requested_tenure_months": 24,
            "prior_delinquencies_12m": 0,
        },
    }
    insuff_txns = [
        {"txn_id": "TXN-IE-101", "date": "2026-11-02", "narration": "NEFT/SBIN0009876/SALARY CREDIT/ZENITH RETAIL/AC 001122334455", "amount_inr": 44000.0, "direction": "CREDIT", "balance_after_inr": 48500.0},
        {"txn_id": "TXN-IE-102", "date": "2026-11-14", "narration": "UPI/9988776655@oksbi/RENTAL PAYMENT", "amount_inr": 16000.0, "direction": "DEBIT", "balance_after_inr": 32500.0},
        {"txn_id": "TXN-IE-103", "date": "2026-11-28", "narration": "ATM CASH WITHDRAWAL", "amount_inr": 9000.0, "direction": "DEBIT", "balance_after_inr": 23500.0},
    ]
    (insuff_dir / "application.json").write_text(json.dumps(insuff_app, indent=2), encoding="utf-8")
    (insuff_dir / "bank_feed.json").write_text(
        json.dumps({"account_holder_pan": "LMNOP4321K", "account_number": "001122334455", "ifsc": "SBIN0009876", "statement_months": 1.0, "transactions": insuff_txns}, indent=2),
        encoding="utf-8",
    )
    bundles["insufficient_evidence"] = insuff_dir

    return bundles


def build_all_synthetic_assets(repo_root: Path) -> dict[str, Any]:
    """Generate both the historical loan book CSV and the 3 canonical borrower bundles."""
    training_dir = repo_root / "data" / "synthetic" / "training"
    training_dir.mkdir(parents=True, exist_ok=True)
    loan_book_path = training_dir / "loan_book.csv"

    df = generate_historical_loan_book(n_samples=5000, random_seed=42)
    df.to_csv(loan_book_path, index=False)

    borrowers_dir = repo_root / "data" / "synthetic" / "borrowers"
    bundles = generate_canonical_borrowers(borrowers_dir)

    return {
        "loan_book_path": str(loan_book_path),
        "n_rows": len(df),
        "default_rate": round(float(df["default_12m"].mean()), 4),
        "splits": df["split"].value_counts().to_dict(),
        "borrower_bundles": {k: str(v) for k, v in bundles.items()},
    }
