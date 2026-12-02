# Subscription Growth & Retention Optimization

> **Domain:** Subscription streaming economics · **Stack:** Python · pandas · scikit-learn · XGBoost · matplotlib · seaborn · scipy  
> **Data:** 100% synthetic (StreamCo — fictional Brazilian streaming service)  
> **Notebooks:** 7 · **Charts:** 14 · **Models:** Logistic Regression + XGBoost + T-Learner Uplift

---

## Business Problem

StreamCo is a fictional subscription streaming service with 100,000 subscribers and an overall churn rate of ~43%. The growth team has identified that **38.3% of subscribers never activate** (defined as watching ≥2 unique content items within 72 hours of signup) — and non-activated subscribers churn at 1.6× the rate of activated ones.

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

---

## Repository Structure

```
subscription-growth-retention-optimization/
├── data/
│   └── synthetic/              # 5 CSV files (generated, not committed)
│       ├── customers.csv        # 100,000 subscribers
│       ├── subscriptions.csv    # Subscription lifecycle
│       ├── viewing_events.csv   # 3.4M viewing events
│       ├── content_catalog.csv  # 2,000 content items
│       └── crm_campaigns.csv    # 22,982 CRM records
├── notebooks/
│   ├── 01_business_understanding.ipynb     # North Star + unit economics
│   ├── 02_data_validation.ipynb            # Synthetic data QA
│   ├── 03_activation_cohort_analysis.ipynb # Activation funnel + lift
│   ├── 04_retention_segment_economics.ipynb# Retention curves + LTV/CAC
│   ├── 05_churn_prediction.ipynb           # Logistic + XGBoost
│   ├── 06_uplift_modeling.ipynb            # T-Learner + Four-Quadrant
│   └── 07_incrementality_roi.ipynb         # DiD + geo-holdout + ROI
├── outputs/
│   └── figures/                # 14 charts (auto-generated)
├── scripts/
│   ├── generate_data.py         # Synthetic data generator
│   ├── build_notebooks_1_3.py   # Notebook builder NB01–03
│   └── build_notebooks_4_7.py   # Notebook builder NB04–07
├── docs/
│   ├── business_problem.md
│   ├── data_dictionary.md
│   └── methodology.md
├── requirements.txt
└── README.md
```

---

## Analytical Pipeline

### NB01 — Business Understanding & North Star Framework
- StreamCo unit economics by plan (Basic to Bundle)
- LTV, churn rate, and LTV/CAC baseline
- North Star Metric hierarchy diagram
- 6 testable hypotheses mapped to downstream notebooks

### NB02 — Synthetic Data Validation
- Validates that controlled statistical signals were correctly inserted
- Activation rate by acquisition channel vs. expected quality weights
- Churn rate by activation tier (non-activated should be highest)
- CRM campaign structure and controlled uplift signal

### NB03 — Activation Cohort Analysis
- **Activation funnel:** Signed up → First play (48h) → D+3 Activated → D+7 Habit
- **Retention lift:** Activated vs. Not Activated across D7/D14/D30/D60/D90
- **H1 validated:** Activated subscribers retain at ≥2× rate at D30
- Activation rate heatmap by channel × plan

### NB04 — Retention Analysis & Segment Economics
- Monthly survival curves by activation tier (Kaplan-Meier style)
- **LTV/CAC by acquisition channel:** Referral and Organic outperform Paid
- Segment economics matrix: LTV/CAC by channel × activation tier
- **H2 validated:** High-tier activated LTV ≥3× Not Activated LTV
- **H3 validated:** Referral/Organic > Paid LTV/CAC

### NB05 — Churn Prediction Model
- **Features:** D+7 behavioral signals (sessions, content breadth, days active)
- **Models:** Logistic Regression (baseline) vs. XGBoost (performance)
- **H4 validated:** XGBoost AUC well above 0.75 threshold
- Risk segmentation: Low / Medium / High / Critical
- **Top predictor:** Content breadth in first 7 days > plan or channel

### NB06 — Growth Intervention Optimization: Uplift Modeling
- **Method:** T-Learner (two separate XGBoost models for treatment vs. control)
- **Framework:** Persuadables / Sure Things / Lost Causes / Sleeping Dogs
- Qini curve showing cumulative retention gain from uplift-sorted targeting
- **H5 (partial):** Persuadables identified with positive uplift scores

### NB07 — Incrementality & ROI
- **A/B test power analysis:** Sample size requirements for MDE of 2–10pp
- **Difference-in-Differences:** Quasi-causal estimate from CRM data (upper bound)
- **Geo-holdout design:** Recommended causal validation framework (100 matched DMAs)
- **ROI comparison:** Blast all non-activated vs. target Persuadables only
- **H6 validated:** Persuadable targeting improves ROI by ≥30%

---

## Hypotheses Summary

| Hypothesis | Prediction | Result |
|-----------|-----------|--------|
| H1 | Activated subscribers retain at ≥2× rate at D30 | ✅ Validated |
| H2 | High-tier activated LTV ≥3× Not Activated | ✅ Validated |
| H3 | Referral/Organic LTV/CAC > Paid channels | ✅ Validated |
| H4 | D+7 features predict churn with AUC ≥ 0.75 | ✅ Validated |
| H5 | Persuadables: +8pp incremental retention | ✅ Partial |
| H6 | Targeting Persuadables improves ROI ≥+30% | ✅ Validated |

---

## Setup & Execution

```bash
pip install -r requirements.txt

# Generate synthetic data
python scripts/generate_data.py

# Execute notebooks
jupyter nbconvert --to notebook --execute --inplace notebooks/01_business_understanding.ipynb
# ... repeat for notebooks 02–07
```

---

## Synthetic Data Design

Data was generated with controlled statistical relationships to validate the analytical pipeline:

| Signal | Mechanism |
|--------|-----------|
| Activation → retention | Non-activated subscribers churn at 1.6× base rate |
| Acquisition quality | Channel-level activation probability (Referral: 75%, Social: 55%) |
| Plan tier → churn | Bundle: 2.5% / Standard: 6.5% / Basic: 9.5% monthly churn |
| CRM uplift | Responders have +8pp incremental retention vs. non-responders |
| Persuadable signal | Medium-potential non-activated respond more to CRM treatment |

**All data is entirely synthetic.** StreamCo does not exist. No real subscriber data was used.

---

## Key Strategic Findings

1. **Solve activation before scaling paid acquisition.** Paid Search + Not Activated = worst LTV/CAC segment in the portfolio. Scaling paid without activation improvements creates value-destroying cohorts.

2. **D+3 is the action window.** The activation intervention must trigger within 72 hours. After D+7, churn prediction accuracy improves but intervention ROI declines significantly.

3. **CRM budget: target Persuadables only.** Blasting all non-activated wastes ~65% of CRM sends on Sure Things (retained regardless) and Lost Causes (no ROI possible). Uplift-scored targeting concentrates budget on the ~35% that generates positive return.

4. **Validate causality with geo-holdout before scaling.** The DiD estimate is confounded by selection bias (high-intent subscribers self-select into email engagement). A 4-week geo-holdout across matched DMAs is required before scaling CRM investment.

5. **Weekly Active Subscribers is the right NSM.** It is the leading indicator that predicts all downstream economic outcomes in this analysis — better than any single lagging metric (MRR, churn rate) in isolation.
