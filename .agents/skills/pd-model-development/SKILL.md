---
name: pd-model-development
description: >-
  Use this skill when designing, training, calibrating, or evaluating TracePD's
  Statistical PD Engine (synthetic credit dataset generation, WOE/IV binning,
  Logistic Regression scorecard, Platt/Isotonic calibration, and AUC/Gini/KS/Brier
  validation). Requires high-reasoning model tier.
---

# Statistical PD Model Development Skill

Build and validate `src/tracepd/pd_model/` as an interpretable, calibrated retail credit risk scorecard.

## Core Principles
1. **Interpretability is mandatory**: Use Weight of Evidence (WOE) transformations + regularized `LogisticRegression`, never opaque black-box ensembles as the primary PD setter.
2. **Calibrated probabilities**: Raw logistic scores must be calibrated on a held-out calibration split (`CalibratedClassifierCV` with `sigmoid` or `isotonic`) so `calibrated_pd` reflects true 12-month default rates.
3. **Cash-flow + application features**: Combine application attributes (`age_years`, `employment_tenure_months`, `prior_delinquencies_12m`) with verified cash-flow ratios (`effective_foir`, `income_stability_cv`, `min_balance_buffer_ratio`, `undisclosed_emi_ratio`).

## Workflow Steps

1. **Synthetic Cohort Generation (`data/synthetic/training/`)**
   - Generate realistic retail borrower records with economically monotonic default drivers (higher FOIR, lower balance buffer, undisclosed obligations, shorter tenure, and prior delinquencies increase default log-odds).
   - Maintain a realistic retail base default rate (~4%–9%) and split into `train` (60%), `calibration` (20%), and `test` (20%) with fixed random seeds.

2. **WOE / IV Feature Engineering (`src/tracepd/pd_model/woe.py`)**
   - Compute smoothed WOE per bin: $\text{WOE}_i = \ln\left(\frac{\%\text{Non-Events}_i + \epsilon}{\%\text{Events}_i + \epsilon}\right)$.
   - Compute Information Value: $\text{IV} = \sum_i (\%\text{Non-Events}_i - \%\text{Events}_i) \times \text{WOE}_i$.
   - Enforce monotonic event-rate ordering across numeric bins so feature attributions (`FeatureContribution`) are explainable to Credit Officers.

3. **Scorecard Fitting & Calibration (`src/tracepd/pd_model/scorecard.py`)**
   - Fit `LogisticRegression` on WOE-transformed training features.
   - Calibrate predicted probabilities on the `calibration` fold.
   - Compute per-applicant `top_risk_drivers` ranked by $|\beta_j \cdot \text{WOE}_j|$ impact toward default.

4. **Validation & Model Card Export**
   - Evaluate on held-out `test` split and save `models/model_card.json` containing:
     - `roc_auc` (target `>= 0.72`), `gini` (`2 * roc_auc - 1`), `ks_statistic` (target `>= 0.30`), `brier_score`.
     - Decile calibration table comparing mean predicted `calibrated_pd` vs. observed default rate.
   - Run `pytest tests/unit/ -k pd_model` to verify determinism and calibration bounds.
