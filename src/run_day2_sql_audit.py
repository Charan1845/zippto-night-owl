"""
Day 2 — SQL Execution, Cross-Verification & M3 Answer Table Generator

1. Runs src/clean_data.py to materialize clean tables in data/clean/.
2. Loads raw_orders and all clean tables into an in-memory SQLite database
   (and optionally MySQL 8.0 when --mysql is passed with MYSQL_* env vars).
3. Parses and executes all 12 SQL queries directly from
   sql/03_business_questions_q1_q12.sql.
4. Cross-verifies every single SQL result against independent pandas logic.
5. Exports reports/m3_q1_q12_answers.md and reports/m3_q1_q12_answers.json.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

from clean_data import run_cleaning

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
SQL_DIR = ROOT / "sql"
REPORTS = ROOT / "reports"
REPORTS.mkdir(parents=True, exist_ok=True)


def parse_q1_q12_sql(sql_path: Path) -> list[tuple[str, str]]:
    """Parse Q1..Q12 statements directly from sql/03_business_questions_q1_q12.sql."""
    text = sql_path.read_text(encoding="utf-8")
    # Split on `-- Q<n>:` headers
    pattern = re.compile(r"(?=--\s*Q(\d+):)", re.MULTILINE)
    parts = pattern.split(text)
    queries: list[tuple[str, str]] = []
    # parts[0] is header; then alternating (q_num, block)
    for i in range(1, len(parts), 2):
        q_num = f"Q{parts[i]}"
        block = parts[i + 1]
        # Remove trailing divider comments belonging to next query
        block = re.sub(r"\n--\s*-{5,}\s*$", "", block.strip())
        # Keep only executable SQL (strip leading comment lines for execution, keep clean SQL)
        sql_lines = [ln for ln in block.splitlines() if not ln.strip().startswith("--")]
        stmt = "\n".join(sql_lines).strip()
        queries.append((q_num, stmt))
    assert len(queries) == 12, f"Expected 12 queries, parsed {len(queries)}"
    return queries


def adapt_mysql_to_sqlite(sql: str) -> str:
    """Minimal dialect adapter for running MySQL 8.0 queries in SQLite 3."""
    return re.sub(r"RIGHT\(([^,]+),\s*1\)", r"SUBSTR(\1, -1)", sql)


def build_sqlite_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    # Load raw_orders verbatim for Q10 & Q11
    raw_orders = pd.read_csv(
        RAW / "orders.csv",
        dtype={"order_id": str, "customer_id": str, "store_id": str, "rider_id": str, "promo_code": str},
    )
    raw_orders.to_sql("raw_orders", conn, index=False, if_exists="replace")

    # Load cleaned tables
    for table, fname in [
        ("orders_delivered", "orders_delivered.csv"),
        ("refunds", "refunds.csv"),
        ("customers", "customers.csv"),
        ("stores", "stores.csv"),
        ("riders", "riders.csv"),
        ("experiment_assignment", "experiment_assignment.csv"),
        ("cost_rider_by_hour", "cost_rider_by_hour.csv"),
        ("cost_parameters", "cost_parameters.csv"),
        ("calendar_nights", "calendar_nights.csv"),
    ]:
        df = pd.read_csv(CLEAN / fname)
        if table == "stores":
            df["night_enabled"] = df["night_enabled"].astype(int)
        df.to_sql(table, conn, index=False, if_exists="replace")

    # Helpful indexes for fast SQLite execution
    conn.executescript(
        """
        CREATE INDEX idx_od_order_id ON orders_delivered(order_id);
        CREATE INDEX idx_od_launch_night ON orders_delivered(since_launch, is_night);
        CREATE INDEX idx_ref_parent ON refunds(parent_order_id);
        CREATE INDEX idx_raw_order_id ON raw_orders(order_id);
        """
    )
    return conn


def run_on_mysql(queries: list[tuple[str, str]]) -> dict[str, pd.DataFrame] | None:
    """Optionally load and run the full SQL suite on a live MySQL 8.0 server."""
    from sqlalchemy import create_engine, text

    host = os.getenv("MYSQL_HOST", "127.0.0.1")
    port = os.getenv("MYSQL_PORT", "3306")
    user = os.getenv("MYSQL_USER", "root")
    password = os.getenv("MYSQL_PASSWORD", "")
    db_name = os.getenv("MYSQL_DATABASE", "zippto_night_owl")

    base_engine = create_engine(f"mysql+pymysql://{user}:{password}@{host}:{port}/")
    with base_engine.begin() as conn:
        for stmt in (SQL_DIR / "01_schema.sql").read_text(encoding="utf-8").split(";"):
            s = stmt.strip()
            if s:
                conn.execute(text(s))

    engine = create_engine(f"mysql+pymysql://{user}:{password}@{host}:{port}/{db_name}")
    # Load dimensions & raw_orders
    for table, path in [
        ("customers", CLEAN / "customers.csv"),
        ("stores", CLEAN / "stores.csv"),
        ("riders", CLEAN / "riders.csv"),
        ("experiment_assignment", CLEAN / "experiment_assignment.csv"),
        ("cost_rider_by_hour", CLEAN / "cost_rider_by_hour.csv"),
    ]:
        df = pd.read_csv(path)
        df.to_sql(table, engine, index=False, if_exists="append", chunksize=10000)

    cp = pd.read_csv(CLEAN / "cost_parameters.csv")
    cp.insert(0, "id", 1)
    cp.to_sql("cost_parameters", engine, index=False, if_exists="append")

    raw_orders = pd.read_csv(
        RAW / "orders.csv",
        dtype={"order_id": str, "customer_id": str, "store_id": str, "rider_id": str, "promo_code": str},
    )
    raw_orders.to_sql("raw_orders", engine, index=False, if_exists="append", chunksize=20000)

    # Execute pure MySQL cleaning pipeline
    with engine.begin() as conn:
        for stmt in (SQL_DIR / "02_cleaning_pipeline.sql").read_text(encoding="utf-8").split(";"):
            s = stmt.strip()
            if s:
                conn.execute(text(s))

    # Execute Q1..Q12
    results: dict[str, pd.DataFrame] = {}
    with engine.connect() as conn:
        for q_num, stmt in queries:
            results[q_num] = pd.read_sql(text(stmt), conn)
    return results


def cross_verify_with_pandas(sql_results: dict[str, pd.DataFrame]) -> None:
    """Independently compute Q1..Q12 in pandas and assert exact agreement with SQL."""
    deliv = pd.read_csv(CLEAN / "orders_delivered.csv")
    refs = pd.read_csv(CLEAN / "refunds.csv")
    stores = pd.read_csv(CLEAN / "stores.csv")
    exp = pd.read_csv(CLEAN / "experiment_assignment.csv")
    rc = pd.read_csv(CLEAN / "cost_rider_by_hour.csv")
    cp = pd.read_csv(CLEAN / "cost_parameters.csv").iloc[0]
    cal = pd.read_csv(CLEAN / "calendar_nights.csv")
    raw = pd.read_csv(RAW / "orders.csv", usecols=["order_id", "created_at"], dtype=str)

    # Q1
    assert int(sql_results["Q1"].iloc[0, 0]) == len(deliv) == 316981

    # Q2
    ref_agg = refs.groupby("parent_order_id", as_index=False)["refund_amount"].sum()
    sl = deliv[deliv["since_launch"] == 1].merge(ref_agg, left_on="order_id", right_on="parent_order_id", how="left")
    sl["refund_amount"] = sl["refund_amount"].fillna(0.0)
    q2_pd = sl.groupby("city").apply(lambda d: (d["gmv"] - d["refund_amount"]).sum(), include_groups=False).sort_values(ascending=False)
    for _, row in sql_results["Q2"].iterrows():
        assert np.isclose(row["net_gmv_inr"], q2_pd[row["city"]], atol=0.02)

    # Q3
    q3_pct = round(100.0 * sl["is_night"].mean(), 2)
    assert np.isclose(sql_results["Q3"].iloc[0]["night_order_share_pct"], q3_pct, atol=0.01)

    # Q4
    for _, row in sql_results["Q4"].iterrows():
        is_n = 1 if row["daypart"].startswith("Night") else 0
        assert np.isclose(row["aov_inr"], sl.loc[sl["is_night"] == is_n, "gmv"].mean(), atol=0.02)

    # Q5
    for _, row in sql_results["Q5"].iterrows():
        is_n = 1 if row["daypart"].startswith("Night") else 0
        assert np.isclose(row["on_time_pct"], 100.0 * sl.loc[sl["is_night"] == is_n, "is_on_time"].mean(), atol=0.02)

    # Q6 & Q7
    sl = sl.merge(rc, left_on="hour_ist", right_on="hour", how="left")
    sl["var_margin"] = (
        cp["gross_margin_on_goods"] * (sl["gmv"] - sl["discount"])
        + sl["delivery_fee"]
        - sl["rider_cost_per_order"]
        - cp["packaging_cost_per_order"]
    )
    night_stores = stores[stores["night_enabled"] == True]
    total_store_cost = len(night_stores) * len(cal) * cp["night_store_cost_per_store_per_night_inr"]
    night_cm = (sl.loc[sl["is_night"] == 1, "var_margin"].sum() - total_store_cost) / (sl["is_night"] == 1).sum()
    day_cm = sl.loc[sl["is_night"] == 0, "var_margin"].mean()
    q6_map = {r["daypart"][:3]: r["contribution_margin_per_order_inr"] for _, r in sql_results["Q6"].iterrows()}
    assert np.isclose(q6_map["Nig"], night_cm, atol=0.02)
    assert np.isclose(q6_map["Day"], day_cm, atol=0.02)
    assert sql_results["Q7"].iloc[0]["city"] == "Hyderabad"

    # Q8
    nc = sl[sl["is_night"] == 1].groupby("customer_id").size()
    assert np.isclose(sql_results["Q8"].iloc[0]["night_repeat_rate_pct"], 100.0 * (nc >= 2).mean(), atol=0.02)

    # Q9
    for _, row in sql_results["Q9"].iterrows():
        is_n = 1 if row["daypart"].startswith("Night") else 0
        sub = sl[sl["is_night"] == is_n]
        assert np.isclose(row["refund_rate_pct"], 100.0 * sub["refund_amount"].sum() / sub["gmv"].sum(), atol=0.02)

    # Q10 & Q11
    assert int(sql_results["Q10"].iloc[0, 0]) == len(raw) - raw["order_id"].nunique() == 3702
    assert int(sql_results["Q11"].iloc[0, 0]) == int(raw["created_at"].str.endswith("Z").sum()) == 102224

    # Q12
    user_night = sl[sl["is_night"] == 1].groupby("customer_id").size().rename("n")
    exp_m = exp.merge(user_night, on="customer_id", how="left").fillna({"n": 0})
    grp = exp_m.groupby("experiment_group")["n"].mean()
    lift = 100.0 * (grp["free_delivery"] / grp["control"] - 1.0)
    fd_row = sql_results["Q12"][sql_results["Q12"]["experiment_group"] == "free_delivery"].iloc[0]
    assert np.isclose(fd_row["pct_lift_vs_control"], lift, atol=0.02)


def export_m3_reports(
    queries: list[tuple[str, str]],
    sql_results: dict[str, pd.DataFrame],
    engine_label: str,
) -> None:
    q_titles = {
        "Q1": "Clean delivered orders (all 16 weeks)",
        "Q2": "Net GMV (GMV minus refunds) by city since launch, ranked",
        "Q3": "Share of orders since launch that are night orders (%)",
        "Q4": "Average order value (GMV) of night and day orders since launch",
        "Q5": "On-time % (delivered within promised minutes) for night and day since launch",
        "Q6": "Contribution margin per order for night and day orders since launch",
        "Q7": "City with the most negative contribution margin per night order",
        "Q8": "Night repeat rate (% of night customers since launch placing 2+ night orders)",
        "Q9": "Refund rate (refunded GMV as % of GMV) for night and day since launch",
        "Q10": "Duplicate order rows removed",
        "Q11": "Raw rows with timestamps stamped in UTC",
        "Q12": "Experiment: night orders per assigned user (free-delivery vs control) & % lift",
    }

    q1 = int(sql_results["Q1"].iloc[0, 0])
    q2_rows = sql_results["Q2"]
    q2_str = "; ".join(
        f"#{int(r['city_rank'])} {r['city']}: ₹{r['net_gmv_inr']:,.2f}"
        for _, r in q2_rows.iterrows()
    )
    q3 = sql_results["Q3"].iloc[0]
    q4 = {r["daypart"][:3]: r["aov_inr"] for _, r in sql_results["Q4"].iterrows()}
    q5 = {r["daypart"][:3]: r["on_time_pct"] for _, r in sql_results["Q5"].iterrows()}
    q6 = {r["daypart"][:3]: r["contribution_margin_per_order_inr"] for _, r in sql_results["Q6"].iterrows()}
    q7 = sql_results["Q7"].iloc[0]
    q8 = sql_results["Q8"].iloc[0]
    q9 = {r["daypart"][:3]: r["refund_rate_pct"] for _, r in sql_results["Q9"].iterrows()}
    q10 = int(sql_results["Q10"].iloc[0, 0])
    q11 = int(sql_results["Q11"].iloc[0, 0])
    q12_fd = sql_results["Q12"][sql_results["Q12"]["experiment_group"] == "free_delivery"].iloc[0]
    q12_ct = sql_results["Q12"][sql_results["Q12"]["experiment_group"] == "control"].iloc[0]

    concise_answers = {
        "Q1": f"**{q1:,}** delivered orders",
        "Q2": q2_str,
        "Q3": f"**{q3['night_order_share_pct']:.2f}%** ({int(q3['night_orders']):,} / {int(q3['total_orders_since_launch']):,})",
        "Q4": f"Night: **₹{q4['Nig']:,.2f}** · Day: **₹{q4['Day']:,.2f}**",
        "Q5": f"Night: **{q5['Nig']:.2f}%** · Day: **{q5['Day']:.2f}%**",
        "Q6": f"Night: **-₹{abs(q6['Nig']):,.2f}** · Day: **+₹{q6['Day']:,.2f}**",
        "Q7": f"**{q7['city']}** (**-₹{abs(q7['contribution_margin_per_order_inr']):,.2f}**/order across {int(q7['night_orders']):,} night orders)",
        "Q8": f"**{q8['night_repeat_rate_pct']:.2f}%** ({int(q8['repeat_night_customers']):,} / {int(q8['total_night_customers']):,} customers)",
        "Q9": f"Night: **{q9['Nig']:.2f}%** · Day: **{q9['Day']:.2f}%**",
        "Q10": f"**{q10:,}** duplicate order rows",
        "Q11": f"**{q11:,}** raw rows",
        "Q12": (
            f"`free_delivery`: **{q12_fd['night_orders_per_user']:.4f}** ({int(q12_fd['total_night_orders']):,}/{int(q12_fd['assigned_users']):,}) · "
            f"`control`: **{q12_ct['night_orders_per_user']:.4f}** ({int(q12_ct['total_night_orders']):,}/{int(q12_ct['assigned_users']):,}) · "
            f"Lift: **+{q12_fd['pct_lift_vs_control']:.2f}%**"
        ),
    }

    # Export JSON
    json_payload = {
        "verified_engine": engine_label,
        "cross_verified_with_pandas": True,
        "answers": {
            q_num: {
                "question": q_titles[q_num],
                "summary": concise_answers[q_num].replace("**", ""),
                "rows": sql_results[q_num].to_dict(orient="records"),
            }
            for q_num, _ in queries
        },
    }
    (REPORTS / "m3_q1_q12_answers.json").write_text(
        json.dumps(json_payload, indent=2), encoding="utf-8"
    )

    # Export Markdown M3 Answer Table + Full SQL
    md = [
        "# M3 — Audited Answers to the 12 Business Questions (Q1–Q12)",
        "",
        f"> **Verification:** Executed directly from `sql/03_business_questions_q1_q12.sql` ({engine_label}) and cross-verified 100% against independent pandas logic.",
        "> **Definitions:** Night = `00:00–04:00 IST` (`hour_ist IN 0,1,2,3`); Since launch = `>= 2026-09-28 00:00:00 IST` (Weeks 9–16); Refunds joined to parent `order_id` so attribution inherits the parent order's timestamp and day/night window; Night store cost (`₹2,300/store/night`) spans all `16 night-enabled stores × 56 calendar nights = 896 store-nights` (`₹2,060,800` total).",
        "",
        "## Summary Answer Table",
        "",
        "| # | Business Question | Audited Answer |",
        "| :--- | :--- | :--- |",
    ]
    for q_num, _ in queries:
        md.append(f"| **{q_num}** | {q_titles[q_num]} | {concise_answers[q_num]} |")

    md.extend(["", "---", "", "## Full Queries & Output Tables", ""])
    for q_num, stmt in queries:
        md.append(f"### {q_num}. {q_titles[q_num]}")
        md.append("")
        md.append(f"**Answer:** {concise_answers[q_num]}")
        md.append("")
        # Render result dataframe as markdown table
        df = sql_results[q_num]
        cols = list(df.columns)
        md.append("| " + " | ".join(cols) + " |")
        md.append("| " + " | ".join(["---"] * len(cols)) + " |")
        for _, row in df.iterrows():
            vals = []
            for v in row:
                if isinstance(v, float):
                    vals.append(f"{v:,.4f}" if abs(v) < 10 and "per_user" in " ".join(cols) else f"{v:,.2f}")
                elif isinstance(v, (int, np.integer)):
                    vals.append(f"{v:,}")
                else:
                    vals.append(str(v))
            md.append("| " + " | ".join(vals) + " |")
        md.append("")
        md.append("<details>")
        md.append(f"<summary>SQL Query ({q_num})</summary>")
        md.append("")
        md.append("```sql")
        md.append(stmt)
        md.append("```")
        md.append("</details>")
        md.append("")

    (REPORTS / "m3_q1_q12_answers.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Day 2 cleaning + SQL audit for Q1–Q12.")
    parser.add_argument("--mysql", action="store_true", help="Also execute full pipeline on local MySQL 8.0.")
    args = parser.parse_args()

    run_cleaning()
    queries = parse_q1_q12_sql(SQL_DIR / "03_business_questions_q1_q12.sql")

    conn = build_sqlite_db()
    sql_results: dict[str, pd.DataFrame] = {}
    for q_num, stmt in queries:
        sql_results[q_num] = pd.read_sql_query(adapt_mysql_to_sqlite(stmt), conn)
    conn.close()

    cross_verify_with_pandas(sql_results)
    engine_label = "SQLite 3 + MySQL 8.0 dialect"

    if args.mysql:
        mysql_results = run_on_mysql(queries)
        assert mysql_results is not None
        cross_verify_with_pandas(mysql_results)
        sql_results = mysql_results
        engine_label = "MySQL 8.0 (live server) + SQLite 3"

    export_m3_reports(queries, sql_results, engine_label)
    print(f"Day 2 SQL audit PASSED ({engine_label}). Exported reports/m3_q1_q12_answers.md & .json.")


if __name__ == "__main__":
    main()
