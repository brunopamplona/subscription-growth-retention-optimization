# Methodology Notes

## Activation Definition

**Activated:** subscriber who watched ≥2 unique content items within D+3 (first 72 hours) of subscription start.

**Rationale:** Early content diversity is a stronger predictor of long-term retention than raw session count. Watching 2 different items signals intentional exploration rather than accidental play. The D+3 window captures the highest-ROI intervention period — after D+7, retention curves have already diverged and CRM conversion rates decline.

**Activation tiers:**
- **High (30% of activated):** Heavy early engagement, diverse categories, ≥5 sessions in D+7
- **Medium (42% of activated):** Moderate engagement, 2–4 sessions in D+7
- **Low (28% of activated):** Minimal engagement, 1 session beyond activation
- **Not Activated:** No activation event in D+3

---

## Churn Model

**Method:** Two-model comparison — Logistic Regression (interpretable baseline) vs. XGBoost (performance).

**Feature window:** D+7 behavioral features only. The model is designed to score subscribers on Day 7, before the main churn window (D14–D30), enabling proactive intervention.

**Primary features:**
- `n_events_d7`: total viewing sessions in first 7 days
- `n_unique_content_d7`: number of distinct content items watched
- `n_unique_categories_d7`: content category diversity
- `n_days_active_d7`: number of distinct days with at least one session
- `n_events_d3`: sessions in first 3 days (activation window)

**Evaluation metric:** ROC-AUC (primary) + Average Precision (secondary).

**Limitation:** Synthetic data with known inserted signals produces artificially high AUC. Real-world performance will be lower. Requires calibration test and holdout on new cohorts before production deployment.

---

## Uplift Modeling: T-Learner

**Method:** T-Learner (Two-Model Approach).

**Definition:**
- Fit model `mu_1(X)`: P(retained | X, Treatment=1) on treated group only
- Fit model `mu_0(X)`: P(retained | X, Treatment=0) on control group only
- Uplift score: `tau(X) = mu_1(X) - mu_0(X)`

**Segments:**
- **Persuadables:** `tau(X) > 0.05` and baseline retention < 70% — positive treatment effect in a population that isn't already retained
- **Sure Things:** baseline P(retained) ≥ 70% and `tau(X) < 0.05` — retained regardless
- **Lost Causes:** baseline P(retained) < 35% and `tau(X) < 0.05` — no meaningful effect
- **Sleeping Dogs:** `tau(X) < -0.05` — treatment may worsen outcomes (e.g., campaign friction)

**Treatment proxy:** CRM campaign `converted` flag (clicked and re-activated). This is NOT a randomized treatment assignment — conversion is likely confounded by subscriber intent. T-Learner scores are therefore **directional estimates**, not causal effects.

**Causal validation:** Requires a randomized experiment. See geo-holdout design in NB07.

---

## Incrementality: Difference-in-Differences

**Method:** Simple DiD comparing retention outcomes between:
- **Treated group:** CRM-converted subscribers (opened, clicked, re-activated)
- **Control group:** CRM-sent but non-converted subscribers

**DiD estimate:** `ATE = E[Retained | Treated] - E[Retained | Control]`

**Limitation:** Selection bias. Subscribers who convert are higher-intent than non-converters. The DiD estimate is an **upper bound** on the true causal effect. The estimate cannot be interpreted as "if we treated the control group, they would retain at the treated rate."

**Recommended causal design:** Geo-holdout experiment
- 100 matched DMAs randomized to treatment (campaign active) vs. holdout (campaign suppressed)
- 8-week pre-period to establish parallel trends
- 4-week test period
- Primary analysis: DiD on DMA-level D30 retention rate
- Secondary analysis: Synthetic Control for robustness

---

## ROI Calculation Assumptions

| Parameter | Value | Source |
|-----------|-------|--------|
| CRM cost per send | R$0.15 | Assumed (email infra + variable) |
| Incremental LTV window | 2 months | Conservative: months retained beyond counterfactual |
| Persuadable share of CRM pool | ~35% | Uplift model segmentation |
| Conversion rate uplift (Persuadables) | 1.8× base rate | Directional estimate from uplift model |

**Note:** These ROI figures are illustrative. Real ROI calculation requires:
1. True causal effect from geo-holdout
2. Actual email infrastructure cost
3. LTV model accounting for plan upgrades, referrals, and lifetime tenure
