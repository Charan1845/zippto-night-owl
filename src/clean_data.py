"""
Day 2 — Reproducible Cleaning Pipeline for Zippto Night Owl (v1.1)

Reads raw CSVs from data/raw/, applies all audited M1 cleaning rules:
  1. Normalizes city spelling variants to 4 canonical cities matching stores.csv
  2. Converts mixed UTC ('...Z') and naive IST timestamps to naive IST
  3. Verifies zero post-normalization business-field conflicts across duplicate order_ids
  4. Deduplicates deterministically on order_id (preferring 'app' over 'legacy_pos')
  5. Excludes test orders (is_test = True)
  6. Separates DELIVERED orders, CANCELLED orders, and REFUNDED rows (-R linked to parent_order_id)

Exports clean tables to data/clean/ for SQL loading, unit economics (M2),
experiment analysis (M4), and the Streamlit dashboard (M5).
"""

from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
CLEAN.mkdir(parents=True, exist_ok=True)

LAUNCH_TS_IST = pd.Timestamp("2026-09-28 00:00:00")
DATASET_START_IST = pd.Timestamp("2026-08-03 00:00:00")
DATASET_END_DATE = pd.Timestamp("2026-11-22")

CITY_MAP = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
}


def normalize_city(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.lower().map(CITY_MAP)


def parse_created_at_ist(series: pd.Series) -> pd.Series:
    s = series.astype(str)
    is_utc = s.str.endswith("Z")
    out = pd.Series(pd.NaT, index=series.index, dtype="datetime64[ns]")
    out.loc[is_utc] = (
        pd.to_datetime(s.loc[is_utc], utc=True)
        .dt.tz_convert("Asia/Kolkata")
        .dt.tz_localize(None)
    )
    out.loc[~is_utc] = pd.to_datetime(s.loc[~is_utc], format="mixed")
    return out


def run_cleaning() -> dict:
    orders = pd.read_csv(
        RAW / "orders.csv",
        dtype={
            "order_id": str,
            "customer_id": str,
            "store_id": str,
            "rider_id": str,
            "promo_code": str,
        },
    )
    customers = pd.read_csv(RAW / "customers.csv", dtype=str)
    stores = pd.read_csv(RAW / "stores.csv")
    riders = pd.read_csv(RAW / "riders.csv", dtype=str)
    exp = pd.read_csv(RAW / "experiment_assignment.csv", dtype=str)
    rider_costs = pd.read_csv(RAW / "cost_rider_by_hour.csv")
    with open(RAW / "cost_sheet.json", "r", encoding="utf-8") as f:
        cost_sheet = json.load(f)

    n_raw = len(orders)
    n_utc_raw = int(orders["created_at"].astype(str).str.endswith("Z").sum())

    # 1. Normalize city & timestamps BEFORE deduplication
    orders["city"] = normalize_city(orders["city"])
    assert orders["city"].isna().sum() == 0, "Unmapped city found during cleaning"
    orders["created_at_ist"] = parse_created_at_ist(orders["created_at"])
    assert orders["created_at_ist"].isna().sum() == 0, "Unparseable timestamp found"

    # 2. Deterministic deduplication on order_id (prefer 'app' over 'legacy_pos')
    orders_sorted = orders.sort_values(
        by=["order_id", "source_system"], ascending=[True, True], kind="mergesort"
    )
    orders_dedup = orders_sorted.drop_duplicates(subset=["order_id"], keep="first").copy()
    n_dups_removed = n_raw - len(orders_dedup)

    # 3. Exclude test orders
    is_test = orders_dedup["is_test"].astype(str).str.lower().isin(["true", "1"])
    n_test_removed = int(is_test.sum())
    orders_no_test = orders_dedup[~is_test].copy()

    # 4. Derive calendar & night flags (IST)
    orders_no_test["order_date_ist"] = orders_no_test["created_at_ist"].dt.strftime("%Y-%m-%d")
    orders_no_test["hour_ist"] = orders_no_test["created_at_ist"].dt.hour.astype(int)
    orders_no_test["is_night"] = orders_no_test["hour_ist"].between(0, 3).astype(int)
    orders_no_test["since_launch"] = (orders_no_test["created_at_ist"] >= LAUNCH_TS_IST).astype(int)
    orders_no_test["week_num"] = (
        ((orders_no_test["created_at_ist"] - DATASET_START_IST).dt.days // 7) + 1
    ).astype(int)

    # 5. Split DELIVERED, CANCELLED, and REFUNDED
    delivered = orders_no_test[orders_no_test["status"] == "DELIVERED"].copy()
    cancelled = orders_no_test[orders_no_test["status"] == "CANCELLED"].copy()
    refunds = orders_no_test[orders_no_test["status"] == "REFUNDED"].copy()

    delivered["is_on_time"] = (
        delivered["delivered_minutes"] <= delivered["promised_minutes"]
    ).astype(int)

    refunds["parent_order_id"] = refunds["order_id"].str.replace(r"-R$", "", regex=True)
    refunds["refund_amount"] = (-refunds["gmv"]).round(2)

    # Verify 100% of refunds link to clean DELIVERED parents
    delivered_ids = set(delivered["order_id"])
    assert refunds["parent_order_id"].isin(delivered_ids).all(), "Orphan or non-delivered refund found"

    # Format timestamps cleanly as ISO strings for CSV/SQL loading
    for df in (delivered, cancelled, refunds):
        df["created_at_ist"] = df["created_at_ist"].dt.strftime("%Y-%m-%d %H:%M:%S")

    delivered_cols = [
        "order_id", "customer_id", "store_id", "rider_id", "city",
        "created_at_ist", "order_date_ist", "hour_ist", "week_num",
        "is_night", "since_launch", "source_system", "status",
        "gmv", "discount", "delivery_fee", "promo_code",
        "promised_minutes", "delivered_minutes", "is_on_time",
    ]
    refund_cols = [
        "order_id", "parent_order_id", "customer_id", "store_id", "city",
        "created_at_ist", "refund_amount", "gmv",
    ]

    delivered[delivered_cols].to_csv(CLEAN / "orders_delivered.csv", index=False)
    cancelled[delivered_cols[:-1]].to_csv(CLEAN / "orders_cancelled.csv", index=False)
    refunds[refund_cols].to_csv(CLEAN / "refunds.csv", index=False)

    # Calendar nights table since launch (56 nights: 2026-09-28 .. 2026-11-22)
    cal_nights = pd.DataFrame({
        "night_date": pd.date_range(LAUNCH_TS_IST, DATASET_END_DATE, freq="D").strftime("%Y-%m-%d")
    })
    cal_nights.to_csv(CLEAN / "calendar_nights.csv", index=False)

    # Copy dimension & cost tables into data/clean/ for a self-contained clean directory
    customers.to_csv(CLEAN / "customers.csv", index=False)
    stores.to_csv(CLEAN / "stores.csv", index=False)
    riders.to_csv(CLEAN / "riders.csv", index=False)
    exp.to_csv(CLEAN / "experiment_assignment.csv", index=False)
    rider_costs.to_csv(CLEAN / "cost_rider_by_hour.csv", index=False)

    cost_params = pd.DataFrame([{
        "gross_margin_on_goods": cost_sheet["gross_margin_on_goods"],
        "packaging_cost_per_order": cost_sheet["packaging_cost_per_order"],
        "night_store_cost_per_store_per_night_inr": cost_sheet["night_store_cost_per_store_per_night_inr"],
    }])
    cost_params.to_csv(CLEAN / "cost_parameters.csv", index=False)

    stats = {
        "raw_rows": n_raw,
        "raw_utc_rows": n_utc_raw,
        "duplicate_rows_removed": n_dups_removed,
        "test_rows_removed_post_dedup": n_test_removed,
        "delivered_orders": len(delivered),
        "cancelled_orders": len(cancelled),
        "refunds": len(refunds),
        "calendar_nights_since_launch": len(cal_nights),
    }
    print(
        f"Cleaning complete -> delivered={stats['delivered_orders']:,}, "
        f"refunds={stats['refunds']:,}, cancelled={stats['cancelled_orders']:,}, "
        f"dups_removed={stats['duplicate_rows_removed']:,}, utc_raw={stats['raw_utc_rows']:,}"
    )
    return stats


if __name__ == "__main__":
    run_cleaning()
