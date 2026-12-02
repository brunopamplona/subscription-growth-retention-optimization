# Data Dictionary — StreamCo Synthetic Dataset

> All data is 100% synthetic. StreamCo is a fictional Brazilian streaming service (~1M subscribers). No real subscriber data was used.
>
> **Cohort scope:** This dataset represents 100,000 new subscribers acquired between January and March 2024 — approximately one quarter of annual new signups. It is not StreamCo's total subscriber base.

---

## customers.csv

| Column | Type | Description |
|--------|------|-------------|
| `customer_id` | string | Unique subscriber ID (`SC0000001` format) |
| `acq_channel` | string | Acquisition channel (Organic / Paid Search / Social Media / Partner Bundle / Affiliate / Referral) |
| `cac` | float | Customer Acquisition Cost in R$ (0 for Organic) |
| `plan` | string | Subscription plan (Basic / Standard / Premium / Bundle) |
| `monthly_price` | float | Monthly subscription price in R$ |
| `region` | string | Brazilian region (Sudeste / Sul / Nordeste / Centro-Oeste / Norte) |
| `age_group` | string | Age group (18-24 / 25-34 / 35-44 / 45-54 / 55+) |
| `join_date` | date | Subscription start date |
| `activated` | bool | Whether subscriber activated (watched ≥2 unique items in D+3) |
| `hours_to_first_play` | float | Hours from signup to first content play (null if not activated) |
| `activation_tier` | string | Activation quality tier (High / Medium / Low / Not Activated) |

---

## subscriptions.csv

| Column | Type | Description |
|--------|------|-------------|
| `subscription_id` | string | Unique subscription ID |
| `customer_id` | string | Foreign key → customers.csv |
| `plan` | string | Subscription plan at signup |
| `monthly_price` | float | Monthly price at signup in R$ |
| `sub_start` | date | Subscription start date |
| `sub_end` | date | Churn date (null if still active) |
| `churned` | int | 1 = churned, 0 = still active |
| `tenure_months` | int | Months subscribed (at churn or at dataset cutoff) |
| `mrr` | float | Monthly Recurring Revenue contribution in R$ |

---

## viewing_events.csv

| Column | Type | Description |
|--------|------|-------------|
| `event_id` | string | Unique event ID |
| `customer_id` | string | Foreign key → customers.csv |
| `content_id` | string | Content item ID (`C00001`–`C02000`) |
| `category` | string | Content category (Drama Series / Reality TV / Movies / Sports / News / Kids / Documentaries) |
| `event_date` | date | Date of viewing event |
| `duration_min` | int | Viewing duration in minutes |

---

## content_catalog.csv

| Column | Type | Description |
|--------|------|-------------|
| `content_id` | string | Unique content ID |
| `category` | string | Content category |
| `avg_duration_min` | int | Average episode/movie duration in minutes |
| `content_type` | string | Type (Series / Movie / Live / Short) |

---

## crm_campaigns.csv

| Column | Type | Description |
|--------|------|-------------|
| `campaign_id` | string | Unique CRM campaign record ID |
| `customer_id` | string | Foreign key → customers.csv |
| `campaign_type` | string | Campaign type (Activation Nudge) |
| `send_date` | date | Date campaign was sent |
| `opened` | int | 1 = subscriber opened the email |
| `clicked` | int | 1 = subscriber clicked a link |
| `converted` | int | 1 = subscriber re-activated after clicking |
| `churned` | int | 1 = subscriber churned (copied from subscriptions) |

---

## Controlled Statistical Relationships

The following relationships were deliberately inserted to allow validation of the analytical pipeline:

| Relationship | Mechanism |
|-------------|-----------|
| Non-activation → churn | `Not Activated` tier uses 1.6× churn multiplier vs. base rate |
| Referral channel quality | Referral has 75% activation probability; Social Media has 55% |
| Bundle plan retention | Bundle churn_base = 2.5%; Basic = 9.5% |
| CRM conversion → retention | Converters have ~+8pp incremental retention vs. non-converters |
| Activation tier depth | High = top 30% of activated (heavy early engagement) |
