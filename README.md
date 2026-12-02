# Subscription Growth & Retention Optimization

> **Domain:** Subscription streaming economics · **Stack:** Python · pandas · scikit-learn · XGBoost · matplotlib · seaborn · scipy  
> **Data:** 100% synthetic (StreamCo — fictional Brazilian streaming service, ~1M subscribers)  
> **Cohort:** 100,000 new subscribers acquired over a 3-month window (Jan–Mar 2024)  
> **Notebooks:** 7 · **Charts:** 14 · **Models:** Logistic Regression + XGBoost + T-Learner Uplift

---

## Business Problem

StreamCo is a fictional Brazilian subscription streaming service with approximately **1 million active subscribers**. This analysis focuses on a **cohort of 100,000 new subscribers acquired between January and March 2024** — roughly 3 months of new signups, representative of the platform's acquisition mix across channels, plans, and regions.

The growth team identified that **38.3% of cohort subscribers never activate** — defined as watching ≥2 unique content items within 72 hours of signup — and non-activated subscribers churn at **1.6× the rate** of activated ones. With ~380,000 new subscribers per year at the platform level, the activation gap represents a structural revenue leak at scale.

**The question:** How do we identify, intervene on, and measure the impact of solving the activation gap — without wasting CRM budget on subscribers who won't respond?

---

## North Star Metric Framework

```
📌 North Star: Weekly Active Subscribers (WAS)
        │
        ├── 🔼 Leading Indicators (predictors)
        │   ├── D+3 Activation Rate (≥2 content items in first 72h)
        │   ├── D+7 Habit Formation (≥3 sessions in first week)
        │   ├── Content Diversity Score
        │   └── CRM Response Rate
        │
        ├── 📉 Lagging Indicators (outcomes)
        │   ├── D30 / D60 / D90 Retention Rate
        │   ├── Monthly Churn Rate
        │   └── LTV by Cohort
        │
        └── 💰 Economic Output
            ├── MRR (Monthly Recurring Revenue)
            ├── Net Revenue Retention (NRR)
            └── Payback Period by Channel
```

![NSM Hierarchy](outputs/figures/01_nsm_hierarchy.png)

---

## NB01 — Business Understanding & Unit Economics

The economic case for solving activation:
- Bundle plan LTV is ~4× Basic LTV, but Basic is 40% of the customer base
- Paid channels (Search, Social) have positive CAC — activation quality determines if they're profitable
- The 38.3% non-activated segment is the highest-ROI growth lever available without acquiring new subscribers

![Unit Economics by Plan](outputs/figures/01_unit_economics.png)

---

## NB02 — Synthetic Data Quality Validation

Before any analysis, we validate that the controlled statistical signals were correctly inserted into the synthetic dataset — ensuring models can recover known patterns.

![Data Validation](outputs/figures/02_data_validation.png)

**Key validations:**
- Activation rate by channel matches expected quality weights (Referral: 75%, Social: 55%)
- Not Activated tier shows highest churn rate — confirming the 1.6× multiplier inserted in generation
- CRM converters show +8pp retention vs. non-converters — the controlled uplift signal

---

## NB03 — Activation Cohort Analysis

**Activation funnel:** From signup to D+7 habit formation — where does StreamCo lose subscribers before they even start?

![Activation Funnel](outputs/figures/03_activation_funnel.png)

**Key finding:** 38,300 subscribers (38.3%) never reach the D+3 activation threshold. Of those who do sign up, ~20% never play anything in the first 48 hours. The funnel drop between "Any play" and "D+3 Activated" is the primary intervention point.

---

## NB04 — Retention Analysis & Segment Economics

### Retention curves by activation tier

Twelve-month survival curves showing the compounding impact of activation quality on long-term retention:

![Retention Curves by Tier](outputs/figures/04_retention_curves.png)

**Hypotheses H1 and H2 validated:** Activated subscribers retain at ≥2× the rate of Not Activated at D30. By M12, the gap is structural — the High tier retains at nearly 3× the Not Activated baseline.

### LTV/CAC by acquisition channel

Which channels generate sustainable unit economics — and which are destroying value?

![Channel Economics](outputs/figures/04_channel_economics.png)

**H3 validated:** Referral and Organic generate the highest LTV/CAC ratios. Paid Search has the highest CAC and, when combined with low activation, produces the worst-performing segment in the portfolio.

### Segment economics matrix: LTV/CAC by channel × activation tier

The diagnostic table that every growth team should build first:

![Segment Economics Heatmap](outputs/figures/04_segment_economics.png)

**Key insight:** The worst segments are **Paid Search + Not Activated** and **Social Media + Not Activated** — high CAC combined with zero activation creates negative-economics customers. The implication is direct: **fix activation before scaling paid acquisition**.

---

## NB05 — Churn Prediction Model

**H4 hypothesis:** D+7 behavioral features predict D30 churn with AUC ≥ 0.75.

Two models compared — Logistic Regression (interpretable baseline) vs. XGBoost (performance):

![Model Performance](outputs/figures/05_model_performance.png)

**H4 partially validated:** XGBoost reaches AUC 0.730, just below the 0.75 threshold. The feature importance chart reveals the dominant signal: **activation status (`activated`) accounts for ~73% of model importance**, followed by plan type (`plan_enc`, ~12%) and monthly price (~7%). Behavioral engagement features (content breadth, days active, session count) contribute only marginally. The implication is that the model largely learns "activated vs. not activated" and "which plan" — not fine-grained behavioral patterns. This is consistent with the synthetic data design, where activation tier is the primary driver of churn probability.

### Risk segmentation

Scoring all 100k subscribers produces four actionable risk buckets:

![Risk Segments](outputs/figures/05_risk_segments.png)

---

## NB06 — Growth Intervention Optimization: Uplift Modeling

Not all high-risk subscribers will respond to a CRM campaign. The Four-Quadrant framework identifies WHO to target:

| Segment | Treatment Effect | Action |
|---------|-----------------|--------|
| **Persuadables** | Positive if treated | ✅ TARGET — these create ROI |
| **Sure Things** | Retained regardless | ⚠️ SKIP — wasted spend |
| **Lost Causes** | Churn regardless | ⛔ SKIP — no ROI possible |
| **Sleeping Dogs** | Churn MORE if treated | 🚫 AVOID — counterproductive |

**Method: T-Learner (Two-Model Approach)**
- Train `mu_1(X)` on treated group: P(retained | X, Treatment=1)
- Train `mu_0(X)` on control group: P(retained | X, Treatment=0)
- Uplift score: `τ(X) = mu_1(X) − mu_0(X)`

### Four-quadrant composition of the CRM pool

![Uplift Segments](outputs/figures/06_uplift_segments.png)

### Qini curve — cumulative retention gain from uplift-sorted targeting

The Qini curve shows how much cumulative retention the model recovers vs. random targeting as we move from highest to lowest uplift score:

![Qini Curve](outputs/figures/06_qini_curve.png)

**Key insight:** Targeting only Persuadables (~35% of the pool) recovers the majority of the incremental retention gain at a fraction of the cost of blasting all non-activated subscribers.

---

## NB07 — Incrementality & ROI

### A/B test power analysis

How large does the experiment need to be to detect a meaningful effect?

![Power Analysis](outputs/figures/07_power_analysis.png)

Detecting a +5pp improvement in retention (a realistic MDE) requires ~3,000 subscribers per arm — well within the available CRM pool size.

### Difference-in-Differences: quasi-causal estimate

Comparing retention outcomes between CRM converters (treated) and non-converters (control):

![DiD Estimate](outputs/figures/07_did_estimate.png)

> ⚠️ **Selection bias caveat:** Subscribers who click and re-activate are higher-intent than non-converters. This DiD estimate is an **upper bound** on the true causal effect. For true incrementality, a geo-holdout experiment is required (design spec in the notebook).

### Campaign ROI: blast all vs. target Persuadables

![Campaign ROI](outputs/figures/07_campaign_roi.png)

**H6 validated:** Targeting only Persuadables improves campaign ROI by well above the +30% threshold. The gain comes from two levers: (1) lower total send cost, (2) higher conversion rate among subscribers with positive uplift scores.

---

## Hypotheses Summary

| Hypothesis | Prediction | Result |
|-----------|-----------|--------|
| H1 | Activated subscribers retain at ≥2× rate at D30 | ✅ Validated |
| H2 | High-tier activated LTV ≥3× Not Activated | ✅ Validated |
| H3 | Referral/Organic LTV/CAC > Paid channels | ✅ Validated |
| H4 | D+7 features predict churn with AUC ≥ 0.75 | ⚠️ Partial (AUC 0.730) |
| H5 | Persuadables: +8pp incremental retention | ✅ Partial |
| H6 | Targeting Persuadables improves ROI ≥+30% | ✅ Validated |

---

## Key Strategic Findings

1. **Solve activation before scaling paid acquisition.** Paid Search + Not Activated = worst LTV/CAC segment. No paid scaling before activation rate ≥70%.

2. **D+3 is the action window.** The activation intervention must trigger within 72 hours. After D+7, churn prediction accuracy improves but intervention ROI declines.

3. **CRM budget: target Persuadables only.** ~65% of CRM sends go to Sure Things and Lost Causes. Uplift-scored targeting concentrates budget on the ~35% that generates positive return.

4. **Validate causality with geo-holdout before scaling.** The DiD estimate is confounded by selection bias. A 4-week geo-holdout across 100 matched DMAs is required before scaling CRM investment.

5. **Weekly Active Subscribers is the right NSM.** It is the leading indicator that predicts all downstream economic outcomes — better than any lagging metric (MRR, churn rate) in isolation.

---

## Repository Structure

```
subscription-growth-retention-optimization/
├── data/
│   └── synthetic/              # 5 CSV files (run generate_data.py first)
├── notebooks/
│   ├── 01_business_understanding.ipynb
│   ├── 02_data_validation.ipynb
│   ├── 03_activation_cohort_analysis.ipynb
│   ├── 04_retention_segment_economics.ipynb
│   ├── 05_churn_prediction.ipynb
│   ├── 06_uplift_modeling.ipynb
│   └── 07_incrementality_roi.ipynb
├── outputs/figures/            # 14 charts (auto-generated on execution)
├── scripts/
│   └── generate_data.py        # Synthetic data generator
├── docs/
│   ├── data_dictionary.md
│   └── methodology.md
└── requirements.txt
```

## Setup

```bash
pip install -r requirements.txt
python scripts/generate_data.py
jupyter notebook
```

---

## Synthetic Data Design

| Signal | Mechanism |
|--------|-----------|
| Activation → retention | Not Activated subscribers churn at 1.6× base rate |
| Channel quality | Referral: 75% activation probability · Social: 55% |
| Plan tier → churn | Bundle: 2.5% / Standard: 6.5% / Basic: 9.5% monthly churn |
| CRM uplift | Responders: +8pp incremental retention vs. non-responders |

**All data is entirely synthetic.** StreamCo does not exist. No real subscriber data was used. The 100,000-subscriber cohort is designed to be representative of a 3-month new-subscriber window from a ~1M-subscriber platform — not the platform's total base.
