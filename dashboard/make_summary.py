"""Make the small summary files used by the dashboard.

The raw challenge data is not pushed to GitHub. This script reads the raw
CSV files from a local data folder and writes only grouped totals.
Run it once from the dashboard folder:

    ZIPPT0_DATA_DIR=../data python make_summary.py

Cleaning is the same as the notebook. Duplicates and test orders are
removed. City spellings are fixed. Legacy UTC time is converted to IST.
Each refund is counted with its original order.
"""

import os
from pathlib import Path

import pandas as pd

data_folder = Path(os.environ.get("ZIPPT0_DATA_DIR", "../data"))
orders = pd.read_csv(data_folder / "orders.csv", low_memory=False)
experiment = pd.read_csv(data_folder / "experiment_assignment.csv")
rider_cost = pd.read_csv(data_folder / "cost_rider_by_hour.csv")

# Fix city spellings.
city_map = {
    "Bengaluru": "Bengaluru",
    "bengaluru ": "Bengaluru",
    "Bangalore": "Bengaluru",
    "BLR": "Bengaluru",
    "Mumbai": "Mumbai",
    "Bombay": "Mumbai",
    "mumbai": "Mumbai",
    "Gurugram": "Gurugram",
    "Gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "Hyderabad": "Hyderabad",
    "hyderabad ": "Hyderabad",
    "Hyd": "Hyderabad",
}
orders["city_clean"] = orders["city"].map(city_map)

# Legacy rows are in UTC. App rows are already in IST.
orders["created_ist"] = pd.NaT
old_system = orders["source_system"] == "legacy_pos"
orders.loc[old_system, "created_ist"] = (
    pd.to_datetime(orders.loc[old_system, "created_at"], utc=True)
    .dt.tz_convert("Asia/Kolkata")
    .dt.tz_localize(None)
)
orders.loc[~old_system, "created_ist"] = pd.to_datetime(
    orders.loc[~old_system, "created_at"]
)

# Keep one row per order_id and remove test orders.
clean = orders.drop_duplicates("order_id", keep="first").copy()
clean = clean[~clean["is_test"]].copy()
print("Clean rows:", len(clean))

delivered = clean[clean["status"] == "DELIVERED"].copy()
refunds = clean[clean["status"] == "REFUNDED"].copy()
print("Delivered rows:", len(delivered))

# Join each refund to its original order. The refund row time is always
# 6 hours later, so the original order gives the correct city and time.
refunds["base_order_id"] = refunds["order_id"].str.removesuffix("-R")
original = delivered.set_index("order_id")
refunds["original_time"] = refunds["base_order_id"].map(original["created_ist"])
refunds["original_city"] = refunds["base_order_id"].map(original["city_clean"])
refunds["original_customer"] = refunds["base_order_id"].map(original["customer_id"])

launch_date = pd.Timestamp("2026-09-28")
since = delivered[delivered["created_ist"] >= launch_date].copy()
since["hour"] = since["created_ist"].dt.hour
since["week"] = ((since["created_ist"] - launch_date).dt.days // 7) + 1
since = since.merge(experiment, on="customer_id", how="left")


def hour_band(hour):
    if hour < 4:
        return "00-04 Night"
    if hour < 12:
        return "04-12 Morning"
    if hour < 18:
        return "12-18 Afternoon"
    return "18-24 Evening"


since["hour_band"] = since["hour"].apply(hour_band)
since["is_night"] = since["hour"] < 4
since["net_revenue"] = 0.22 * (since["gmv"] - since["discount"]) + since["delivery_fee"]
rider_by_hour = rider_cost.set_index("hour")["rider_cost_per_order"]
since["rider_cost"] = since["hour"].map(rider_by_hour)
since["on_time"] = (since["delivered_minutes"] <= since["promised_minutes"]).astype(int)

# Group delivered orders for the dashboard filters.
summary = (
    since.groupby(["city_clean", "week", "hour_band", "is_night", "experiment_group"])
    .agg(
        orders=("order_id", "count"),
        gmv=("gmv", "sum"),
        delivery_fee=("delivery_fee", "sum"),
        net_revenue=("net_revenue", "sum"),
        rider_cost=("rider_cost", "sum"),
        on_time_orders=("on_time", "sum"),
    )
    .reset_index()
    .rename(columns={"city_clean": "city"})
)

# Add refund GMV to the group of the original order. Refund GMV is negative.
refunds_since = refunds[refunds["original_time"] >= launch_date].copy()
refunds_since["hour"] = refunds_since["original_time"].dt.hour
refunds_since["week"] = ((refunds_since["original_time"] - launch_date).dt.days // 7) + 1
refunds_since["hour_band"] = refunds_since["hour"].apply(hour_band)
refunds_since["is_night"] = refunds_since["hour"] < 4
refunds_since = refunds_since.merge(
    experiment, left_on="original_customer", right_on="customer_id", how="left"
)
refund_summary = (
    refunds_since.groupby(
        ["original_city", "week", "hour_band", "is_night", "experiment_group"]
    )["gmv"]
    .sum()
    .reset_index()
    .rename(columns={"original_city": "city", "gmv": "refund_gmv"})
)
summary = summary.merge(
    refund_summary,
    on=["city", "week", "hour_band", "is_night", "experiment_group"],
    how="left",
)
summary["refund_gmv"] = summary["refund_gmv"].fillna(0)
summary.to_csv("summary.csv", index=False)
print("summary.csv rows:", len(summary), "orders:", summary["orders"].sum())

# Repeat rate needs one row per customer, so I save it city by city.
night = since[since["is_night"]]
repeat_rows = []
for city, part in night.groupby("city_clean"):
    counts = part.groupby("customer_id").size()
    repeat_rows.append(
        {
            "city": city,
            "night_customers": len(counts),
            "customers_with_2_or_more": int((counts >= 2).sum()),
            "repeat_rate_percent": round(100 * (counts >= 2).mean(), 2),
        }
    )
pd.DataFrame(repeat_rows).to_csv("city_repeat.csv", index=False)
print("city_repeat.csv saved")
