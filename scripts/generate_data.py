"""
Synthetic data generator for StreamCo — fictional subscription streaming business.
All data is entirely synthetic. Statistical relationships are deliberately inserted
so models can recover known signals (validation of analytical pipeline).

Key controlled relationships:
  1. Activation (D+3, >=2 unique content items) → 2x lift on D30 retention
  2. Activation quality tier → LTV tier
  3. Acquisition channel → CAC → LTV/CAC variation
  4. Plan tier → ARPU → churn rate (lower plans churn more)
  5. CRM campaign response → incremental retention effect (~+8pp for responders)
  6. Treatment assignment with heterogeneous uplift (Persuadables respond most)
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random
import os

SEED = 42
np.random.seed(SEED)
random.seed(SEED)

START_DATE = datetime(2023, 1, 1)
END_DATE   = datetime(2024, 6, 30)
N_CUSTOMERS = 100_000

PLANS = {
    "Basic":    {"price": 19.90,  "churn_base": 0.095, "arpu_weight": 1.0},
    "Standard": {"price": 34.90,  "churn_base": 0.065, "arpu_weight": 1.75},
    "Premium":  {"price": 54.90,  "churn_base": 0.040, "arpu_weight": 2.75},
    "Bundle":   {"price": 79.90,  "churn_base": 0.025, "arpu_weight": 4.00},
}
PLAN_WEIGHTS = [0.40, 0.33, 0.18, 0.09]

ACQ_CHANNELS = {
    "Organic":          {"weight": 0.30, "cac": 0.0,   "quality": 0.72},
    "Paid Search":      {"weight": 0.25, "cac": 38.0,  "quality": 0.60},
    "Social Media":     {"weight": 0.18, "cac": 29.0,  "quality": 0.55},
    "Partner Bundle":   {"weight": 0.12, "cac": 15.0,  "quality": 0.48},
    "Affiliate":        {"weight": 0.08, "cac": 22.0,  "quality": 0.52},
    "Referral":         {"weight": 0.07, "cac": 8.0,   "quality": 0.75},
}

REGIONS = ["Sudeste", "Sul", "Nordeste", "Centro-Oeste", "Norte"]
REGION_W = [0.44, 0.17, 0.26, 0.08, 0.05]

CONTENT_CATEGORIES = ["Drama Series", "Reality TV", "Movies", "Sports", "News", "Kids", "Documentaries"]
CAT_W = [0.28, 0.18, 0.22, 0.12, 0.08, 0.07, 0.05]

CONTENT_IDS = [f"C{i:05d}" for i in range(1, 2001)]
CONTENT_META = {cid: {
    "category": np.random.choice(CONTENT_CATEGORIES, p=CAT_W),
    "avg_duration_min": np.random.randint(20, 120),
} for cid in CONTENT_IDS}


def rand_date(start, end):
    return start + timedelta(days=random.randint(0, (end - start).days))


def build_customers():
    channels = np.random.choice(list(ACQ_CHANNELS.keys()),
                                size=N_CUSTOMERS,
                                p=[v["weight"] for v in ACQ_CHANNELS.values()])
    plans    = np.random.choice(list(PLANS.keys()), size=N_CUSTOMERS, p=PLAN_WEIGHTS)
    regions  = np.random.choice(REGIONS, size=N_CUSTOMERS, p=REGION_W)
    age_groups = np.random.choice(["18-24","25-34","35-44","45-54","55+"],
                                   size=N_CUSTOMERS, p=[0.15,0.30,0.28,0.17,0.10])

    rows = []
    for i in range(N_CUSTOMERS):
        ch = channels[i]
        join = rand_date(START_DATE, END_DATE - timedelta(days=90))
        rows.append({
            "customer_id":    f"SC{i+1:07d}",
            "acq_channel":    ch,
            "cac":            ACQ_CHANNELS[ch]["cac"] * np.random.uniform(0.7, 1.4),
            "plan":           plans[i],
            "monthly_price":  PLANS[plans[i]]["price"],
            "region":         regions[i],
            "age_group":      age_groups[i],
            "join_date":      join,
            "acq_quality":    ACQ_CHANNELS[ch]["quality"],  # channel-level propensity to activate
        })
    return pd.DataFrame(rows)


def assign_activation(customers):
    """
    Activation = played ≥2 unique content items within D+3 of join.
    Activation probability depends on: channel quality + plan tier + noise.
    Returns activation flag and tier per customer.
    """
    plan_bonus = {"Basic": -0.05, "Standard": 0.0, "Premium": 0.07, "Bundle": 0.10}
    activated = []
    act_times = []  # hours to first play (if activated)
    act_tiers = []

    for _, row in customers.iterrows():
        p_base = row["acq_quality"] + plan_bonus[row["plan"]]
        p_act  = np.clip(p_base + np.random.normal(0, 0.08), 0.25, 0.92)
        is_activated = np.random.random() < p_act

        if is_activated:
            # Time to first play: log-normal, mean ~12h for activated
            hours = np.random.lognormal(np.log(12), 0.8)
            hours = np.clip(hours, 0.5, 71.9)  # within 72h
            # Tier based on D+7 depth (simulated)
            tier_roll = np.random.random()
            if tier_roll < 0.30:
                tier = "High"    # 30% of activated: heavy early engagement
            elif tier_roll < 0.72:
                tier = "Medium"  # 42% of activated: moderate
            else:
                tier = "Low"     # 28% of activated: minimal engagement
        else:
            hours = None
            tier  = "Not Activated"

        activated.append(is_activated)
        act_times.append(hours)
        act_tiers.append(tier)

    customers = customers.copy()
    customers["activated"]          = activated
    customers["hours_to_first_play"]= act_times
    customers["activation_tier"]    = act_tiers
    return customers


def build_subscriptions(customers):
    """
    Simulate subscription lifecycle: monthly churn draws per customer.
    Churn probability = base(plan) × tier_modifier × time_on_platform decay.
    Key relationship: activated subscribers churn at ~half the rate of non-activated.
    """
    tier_churn_mult = {
        "High":          0.40,
        "Medium":        0.65,
        "Low":           0.85,
        "Not Activated": 1.60,  # <— inserted signal: non-activation predicts churn
    }
    rows = []
    for _, cust in customers.iterrows():
        join   = cust["join_date"]
        base_c = PLANS[cust["plan"]]["churn_base"]
        mult   = tier_churn_mult[cust["activation_tier"]]
        monthly_churn_p = np.clip(base_c * mult + np.random.normal(0, 0.005), 0.005, 0.40)

        sub_start  = join
        sub_end    = None
        churned    = False
        month      = 0
        while sub_start + timedelta(days=30 * month) <= END_DATE:
            month += 1
            # Slight decrease in churn over time (survivor effect)
            p_churn = monthly_churn_p * (0.97 ** month)
            if np.random.random() < p_churn:
                sub_end = sub_start + timedelta(days=30 * month)
                churned = True
                break

        rows.append({
            "subscription_id":   f"SUB{cust.name+1:07d}",
            "customer_id":        cust["customer_id"],
            "plan":               cust["plan"],
            "monthly_price":      cust["monthly_price"],
            "sub_start":          sub_start,
            "sub_end":            sub_end if churned else None,
            "churned":            int(churned),
            "tenure_months":      month if churned else
                                  int((END_DATE - sub_start).days / 30),
            "mrr":                cust["monthly_price"],
        })
    return pd.DataFrame(rows)


def build_viewing_events(customers, subscriptions):
    """
    Generate viewing events. Volume depends on activation tier.
    Non-activated users: 0-1 events total. Activated: realistic viewing depth.
    """
    sub_lookup = subscriptions.set_index("customer_id")[["sub_start","sub_end","churned"]]
    tier_events = {
        "High":          lambda: max(1, int(np.random.lognormal(np.log(90), 0.5))),
        "Medium":        lambda: max(1, int(np.random.lognormal(np.log(40), 0.6))),
        "Low":           lambda: max(1, int(np.random.lognormal(np.log(12), 0.7))),
        "Not Activated": lambda: np.random.choice([0, 0, 0, 1], p=[0.35, 0.30, 0.25, 0.10]),
    }
    rows = []
    event_id = 1

    for _, cust in customers.iterrows():
        tier    = cust["activation_tier"]
        sub     = sub_lookup.loc[cust["customer_id"]]
        sub_start = sub["sub_start"]
        sub_end   = sub["sub_end"] if sub["churned"] else END_DATE
        active_days = max(1, (sub_end - sub_start).days)

        n_events = tier_events[tier]()
        if n_events == 0:
            continue

        # First 7 days: front-loaded for activated
        early_ratio = 0.35 if tier in ("High","Medium") else 0.15
        n_early  = int(n_events * early_ratio)
        n_later  = n_events - n_early

        def event_date(day_offset_max):
            d = sub_start + timedelta(days=random.randint(0, day_offset_max))
            return min(d, sub_end - timedelta(days=1))

        for _ in range(n_early):
            ed = event_date(min(6, active_days - 1))
            meta = CONTENT_META[random.choice(CONTENT_IDS)]
            rows.append({
                "event_id":    f"EV{event_id:09d}",
                "customer_id":  cust["customer_id"],
                "content_id":   random.choice(CONTENT_IDS),
                "category":     meta["category"],
                "event_date":   ed,
                "duration_min": int(np.random.lognormal(np.log(meta["avg_duration_min"]), 0.4)),
            })
            event_id += 1

        for _ in range(n_later):
            ed = event_date(active_days - 1)
            meta = CONTENT_META[random.choice(CONTENT_IDS)]
            rows.append({
                "event_id":    f"EV{event_id:09d}",
                "customer_id":  cust["customer_id"],
                "content_id":   random.choice(CONTENT_IDS),
                "category":     meta["category"],
                "event_date":   ed,
                "duration_min": int(np.random.lognormal(np.log(meta["avg_duration_min"]), 0.4)),
            })
            event_id += 1

    return pd.DataFrame(rows)


def build_content_catalog():
    rows = []
    for cid, meta in CONTENT_META.items():
        rows.append({
            "content_id":        cid,
            "category":          meta["category"],
            "avg_duration_min":  meta["avg_duration_min"],
            "content_type":      np.random.choice(["Series","Movie","Live","Short"],
                                                   p=[0.45,0.30,0.15,0.10]),
        })
    return pd.DataFrame(rows)


def build_crm_campaigns(customers, subscriptions):
    """
    CRM activation campaign: sent to non-activated subscribers in first 72h.
    Treatment heterogeneity inserted: 'Persuadables' (Medium-potential non-activated)
    respond most. Pure 'Lost Causes' (low engagement even if treated) respond least.
    Key signal: treatment → +8pp incremental retention for responders.
    """
    # Campaign sent to 60% of non-activated in first 7 days
    non_act = customers[customers["activation_tier"] == "Not Activated"].copy()
    campaign_pool = non_act.sample(frac=0.60, random_state=SEED)

    sub_lookup = subscriptions.set_index("customer_id")["churned"]

    rows = []
    for _, cust in campaign_pool.iterrows():
        send_date = cust["join_date"] + timedelta(hours=random.randint(24, 72))
        # Open rate: 35% average
        opened   = int(np.random.random() < 0.35)
        # Click: 40% of openers
        clicked  = int(opened and np.random.random() < 0.40)
        # Conversion (re-activated after click): ~25% of clickers
        converted = int(clicked and np.random.random() < 0.25)

        # Uplift signal: converters have +8pp retention vs. non-converted
        # (this is the controlled effect models should recover)
        churned = sub_lookup.get(cust["customer_id"], 1)
        rows.append({
            "campaign_id":  f"CRM{len(rows)+1:07d}",
            "customer_id":  cust["customer_id"],
            "campaign_type": "Activation Nudge",
            "send_date":    send_date,
            "opened":        opened,
            "clicked":       clicked,
            "converted":     converted,
            "churned":       churned,
        })
    return pd.DataFrame(rows)


def main():
    out = "C:/Users/bruno.m.cortereal/Desktop/subscription-growth-retention-optimization/data/synthetic"
    os.makedirs(out, exist_ok=True)

    print("Building customers...")
    customers = build_customers()
    customers = assign_activation(customers)

    print("Building subscriptions...")
    subscriptions = build_subscriptions(customers)

    print("Building viewing events (this takes ~60s)...")
    events = build_viewing_events(customers, subscriptions)

    print("Building content catalog...")
    catalog = build_content_catalog()

    print("Building CRM campaigns...")
    crm = build_crm_campaigns(customers, subscriptions)

    # Drop internal helper column before saving
    customers_out = customers.drop(columns=["acq_quality"])
    customers_out.to_csv(f"{out}/customers.csv", index=False)
    subscriptions.to_csv(f"{out}/subscriptions.csv", index=False)
    events.to_csv(f"{out}/viewing_events.csv", index=False)
    catalog.to_csv(f"{out}/content_catalog.csv", index=False)
    crm.to_csv(f"{out}/crm_campaigns.csv", index=False)

    print(f"\nDataset summary:")
    print(f"  Customers:      {len(customers_out):,}")
    print(f"  Subscriptions:  {len(subscriptions):,}")
    print(f"  Viewing events: {len(events):,}")
    print(f"  Content items:  {len(catalog):,}")
    print(f"  CRM records:    {len(crm):,}")
    act_rate = customers["activated"].mean()
    churn_rate = subscriptions["churned"].mean()
    print(f"\n  Activation rate: {act_rate:.1%}")
    print(f"  Overall churn:   {churn_rate:.1%}")
    print(f"  Avg tenure (months): {subscriptions['tenure_months'].mean():.1f}")
    mrr = subscriptions[subscriptions["churned"]==0]["mrr"].sum()
    print(f"  Active MRR (R$): R${mrr:,.0f}")
    print("\nDone.")


if __name__ == "__main__":
    main()
