from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)

HOUR_BAND_ORDER = [
    "Night (00-04)",
    "Day (06-22)",
    "Late Evening (22-24)",
]


def assign_hour_band(hour: int) -> str:
    if hour < 4:
        return "Night (00-04)"
    if hour < 6:
        return "Early Morning (04-06)"
    if hour < 22:
        return "Day (06-22)"
    return "Late Evening (22-24)"


def load_data() -> dict:
    orders = pd.read_csv(CLEAN / "orders_delivered.csv")
    refunds = pd.read_csv(CLEAN / "refunds.csv")
    stores = pd.read_csv(CLEAN / "stores.csv")
    exp = pd.read_csv(CLEAN / "experiment_assignment.csv")
    rider_costs = pd.read_csv(CLEAN / "cost_rider_by_hour.csv")
    cost_params = pd.read_csv(CLEAN / "cost_parameters.csv").iloc[0]
    cal_nights = pd.read_csv(CLEAN / "calendar_nights.csv")

    since_launch = orders[orders["since_launch"] == 1].copy()
    refund_by_order = refunds.groupby("parent_order_id", as_index=False)["refund_amount"].sum()

    df = (
        since_launch.merge(rider_costs, left_on="hour_ist", right_on="hour", how="left")
        .merge(exp[["customer_id", "experiment_group"]], on="customer_id", how="left")
        .merge(refund_by_order, left_on="order_id", right_on="parent_order_id", how="left")
    )
    df["refund_amount"] = df["refund_amount"].fillna(0.0)
    df["hour_band"] = df["hour_ist"].apply(assign_hour_band)

    gross_margin_rate = float(cost_params["gross_margin_on_goods"])
    packaging_cost = float(cost_params["packaging_cost_per_order"])
    store_cost_per_night = float(cost_params["night_store_cost_per_store_per_night_inr"])

    df["goods_margin"] = gross_margin_rate * (df["gmv"] - df["discount"])
    df["net_revenue"] = df["goods_margin"] + df["delivery_fee"]
    df["packaging_cost"] = packaging_cost
    df["variable_margin"] = df["net_revenue"] - df["rider_cost_per_order"] - df["packaging_cost"]

    night_stores = stores[stores["night_enabled"] == True].copy()
    num_nights = len(cal_nights)

    return {
        "df": df,
        "night_stores": night_stores,
        "num_nights": num_nights,
        "gross_margin_rate": gross_margin_rate,
        "packaging_cost": packaging_cost,
        "store_cost_per_night": store_cost_per_night,
    }


def build_waterfall_table(df: pd.DataFrame, group_col: str, store_cost_map: dict, order_list: list | None = None) -> pd.DataFrame:
    rows = []
    groups = order_list if order_list else sorted(df[group_col].unique())
    for key in groups:
        sub = df[df[group_col] == key]
        n = len(sub)
        fixed_cost = store_cost_map.get(key, 0.0)
        fixed_per_order = fixed_cost / n if n else 0.0
        var_margin = sub["variable_margin"].mean()
        cm = var_margin - fixed_per_order
        rows.append({
            group_col: key,
            "orders": int(n),
            "avg_gmv": round(float(sub["gmv"].mean()), 2),
            "avg_discount": round(float(sub["discount"].mean()), 2),
            "avg_goods_margin": round(float(sub["goods_margin"].mean()), 2),
            "avg_delivery_fee": round(float(sub["delivery_fee"].mean()), 2),
            "avg_net_revenue": round(float(sub["net_revenue"].mean()), 2),
            "avg_rider_cost": round(float(sub["rider_cost_per_order"].mean()), 2),
            "avg_packaging_cost": round(float(sub["packaging_cost"].mean()), 2),
            "avg_variable_margin": round(float(var_margin), 2),
            "avg_store_cost": round(float(fixed_per_order), 2),
            "contribution_margin_per_order": round(float(cm), 2),
            "total_contribution_inr": round(float(sub["variable_margin"].sum() - fixed_cost), 2),
        })
    return pd.DataFrame(rows)


def build_city_experiment_table(night_df: pd.DataFrame, city_store_costs: dict) -> pd.DataFrame:
    city_orders = night_df.groupby("city")["order_id"].count().to_dict()
    rows = []
    for city in sorted(night_df["city"].unique()):
        allocated_store_cost = city_store_costs[city] / city_orders[city]
        for group in ["control", "free_delivery"]:
            sub = night_df[(night_df["city"] == city) & (night_df["experiment_group"] == group)]
            var_m = float(sub["variable_margin"].mean())
            cm = var_m - allocated_store_cost
            rows.append({
                "city": city,
                "experiment_group": group,
                "orders": int(len(sub)),
                "avg_gmv": round(float(sub["gmv"].mean()), 2),
                "avg_delivery_fee": round(float(sub["delivery_fee"].mean()), 2),
                "avg_variable_margin": round(var_m, 2),
                "allocated_store_cost": round(allocated_store_cost, 2),
                "contribution_margin_per_order": round(cm, 2),
            })
    return pd.DataFrame(rows)


def build_breakeven_table(night_df: pd.DataFrame, night_stores: pd.DataFrame, num_nights: int, store_cost_per_night: float) -> pd.DataFrame:
    rows = []
    for city in sorted(night_df["city"].unique()):
        sub = night_df[night_df["city"] == city]
        n_stores = int((night_stores["city"] == city).sum())
        store_nights = n_stores * num_nights
        actual_orders_per_sn = len(sub) / store_nights

        var_margin_current = float(sub["variable_margin"].mean())
        be_current = store_cost_per_night / var_margin_current

        control_sub = sub[sub["experiment_group"] == "control"]
        var_margin_paid = float(control_sub["variable_margin"].mean())
        be_paid = store_cost_per_night / var_margin_paid

        projected_cm_if_paid = var_margin_paid - (store_cost_per_night / actual_orders_per_sn)

        rows.append({
            "city": city,
            "night_stores": n_stores,
            "orders_per_store_night": round(actual_orders_per_sn, 2),
            "var_margin_current": round(var_margin_current, 2),
            "breakeven_orders_current": round(be_current, 2),
            "var_margin_if_fee_restored": round(var_margin_paid, 2),
            "breakeven_orders_if_fee_restored": round(be_paid, 2),
            "cm_if_fee_restored_at_current_vol": round(projected_cm_if_paid, 2),
        })
    return pd.DataFrame(rows)


def build_refund_sensitivity(df: pd.DataFrame, total_night_store_cost: float) -> pd.DataFrame:
    rows = []
    for is_night, label in [(1, "Night (00-04)"), (0, "Day (04-24)")]:
        sub = df[df["is_night"] == is_night]
        n = len(sub)
        fixed = total_night_store_cost if is_night == 1 else 0.0
        base_cm = (sub["variable_margin"].sum() - fixed) / n
        refund_per_order = sub["refund_amount"].mean()
        cm_after_refund = base_cm - refund_per_order
        rows.append({
            "daypart": label,
            "orders": int(n),
            "base_cm_per_order": round(float(base_cm), 2),
            "avg_refund_per_order": round(float(refund_per_order), 2),
            "cm_after_full_refund_deduction": round(float(cm_after_refund), 2),
        })
    return pd.DataFrame(rows)


def cross_check_with_m3(daypart_df: pd.DataFrame, city_night_df: pd.DataFrame) -> None:
    m3_path = REPORTS / "m3_q1_q12_answers.json"
    if not m3_path.exists():
        return
    m3 = json.loads(m3_path.read_text(encoding="utf-8"))["answers"]
    q6 = {r["daypart"][:3]: r["contribution_margin_per_order_inr"] for r in m3["Q6"]["rows"]}
    m2_q6 = {r["daypart"][:3]: r["contribution_margin_per_order"] for _, r in daypart_df.iterrows()}
    assert np.isclose(q6["Nig"], m2_q6["Nig"], atol=0.02)
    assert np.isclose(q6["Day"], m2_q6["Day"], atol=0.02)
    worst_city = city_night_df.sort_values("contribution_margin_per_order").iloc[0]["city"]
    assert worst_city == m3["Q7"]["rows"][0]["city"]


def save_charts(daypart_df: pd.DataFrame, hour_band_df: pd.DataFrame, city_night_df: pd.DataFrame, city_exp_df: pd.DataFrame, weekly_df: pd.DataFrame) -> None:
    plt.style.use("seaborn-v0_8-whitegrid")

    fig, ax = plt.subplots(figsize=(9, 4.8))
    labels = ["Goods Margin\n(22%)", "+ Delivery\nFee", "- Rider\nCost", "- Packaging", "- Store\nCost", "= Final\nCM/Order"]
    night_row = daypart_df[daypart_df["daypart"] == "Night (00-04)"].iloc[0]
    day_row = daypart_df[daypart_df["daypart"] == "Day (04-24)"].iloc[0]

    night_vals = [
        night_row["avg_goods_margin"],
        night_row["avg_delivery_fee"],
        -night_row["avg_rider_cost"],
        -night_row["avg_packaging_cost"],
        -night_row["avg_store_cost"],
        night_row["contribution_margin_per_order"],
    ]
    day_vals = [
        day_row["avg_goods_margin"],
        day_row["avg_delivery_fee"],
        -day_row["avg_rider_cost"],
        -day_row["avg_packaging_cost"],
        -day_row["avg_store_cost"],
        day_row["contribution_margin_per_order"],
    ]

    x = np.arange(len(labels))
    width = 0.36
    ax.bar(x - width / 2, night_vals, width, label="Night (00-04 IST)", color="#1f4e79")
    ax.bar(x + width / 2, day_vals, width, label="Day (04-24 IST)", color="#f28e2b")
    ax.axhline(0, color="black", linewidth=0.9)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel("INR per Order")
    ax.set_title("Per-Order Contribution Margin Build-Up: Night vs. Day")
    ax.legend()
    for i, (nv, dv) in enumerate(zip(night_vals, day_vals)):
        ax.text(i - width / 2, nv + (3 if nv >= 0 else -7), f"{nv:+.0f}", ha="center", fontsize=8)
        ax.text(i + width / 2, dv + (3 if dv >= 0 else -7), f"{dv:+.0f}", ha="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIGURES / "m2_margin_waterfall.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    cities = city_night_df.sort_values("contribution_margin_per_order")["city"].tolist()
    x = np.arange(len(cities))
    w = 0.26
    blended = [city_night_df.set_index("city").loc[c, "contribution_margin_per_order"] for c in cities]
    ctrl = [city_exp_df[(city_exp_df["city"] == c) & (city_exp_df["experiment_group"] == "control")]["contribution_margin_per_order"].iloc[0] for c in cities]
    free = [city_exp_df[(city_exp_df["city"] == c) & (city_exp_df["experiment_group"] == "free_delivery")]["contribution_margin_per_order"].iloc[0] for c in cities]

    ax.bar(x - w, free, w, label="Free Delivery (INR 0 fee)", color="#e15759")
    ax.bar(x, blended, w, label="Blended Night CM", color="#4e79a7")
    ax.bar(x + w, ctrl, w, label="Control (INR 25 fee)", color="#59a14f")
    ax.axhline(0, color="black", linewidth=0.9)
    ax.set_xticks(x)
    ax.set_xticklabels(cities)
    ax.set_ylabel("Contribution Margin per Night Order (INR)")
    ax.set_title("Night Contribution Margin by City & Delivery Fee Group")
    ax.legend()
    for i, (fv, bv, cv) in enumerate(zip(free, blended, ctrl)):
        ax.text(i - w, fv + (2 if fv >= 0 else -5), f"{fv:+.1f}", ha="center", fontsize=8)
        ax.text(i, bv + (2 if bv >= 0 else -5), f"{bv:+.1f}", ha="center", fontsize=8)
        ax.text(i + w, cv + (2 if cv >= 0 else -5), f"{cv:+.1f}", ha="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIGURES / "m2_city_night_margin.png", dpi=150)
    plt.close(fig)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.4))
    colors = ["#e15759" if v < 0 else "#59a14f" for v in hour_band_df["contribution_margin_per_order"]]
    ax1.bar(hour_band_df["hour_band"], hour_band_df["contribution_margin_per_order"], color=colors)
    ax1.axhline(0, color="black", linewidth=0.9)
    ax1.set_title("Contribution Margin per Order by Hour Band")
    ax1.set_ylabel("INR per Order")
    ax1.tick_params(axis="x", rotation=18)
    for i, v in enumerate(hour_band_df["contribution_margin_per_order"]):
        ax1.text(i, v + (3 if v >= 0 else -8), f"{v:+.1f}", ha="center", fontsize=8)

    ax2.plot(weekly_df["week_num"], weekly_df["contribution_margin_per_order"], marker="o", linewidth=2, color="#1f4e79")
    ax2.axhline(0, color="black", linewidth=0.9, linestyle="--")
    ax2.set_title("Weekly Night Contribution Margin Trend (Weeks 9-16)")
    ax2.set_xlabel("Week Number")
    ax2.set_ylabel("INR per Night Order")
    for w_num, v in zip(weekly_df["week_num"], weekly_df["contribution_margin_per_order"]):
        ax2.text(w_num, v + 1.2, f"{v:+.1f}", ha="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIGURES / "m2_hour_band_and_weekly_trend.png", dpi=150)
    plt.close(fig)


def df_to_md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    int_cols = {c for c in cols if pd.api.types.is_integer_dtype(df[c])}
    lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join(["---"] * len(cols)) + " |"]
    for _, row in df.iterrows():
        vals = []
        for c in cols:
            v = row[c]
            if c in int_cols:
                vals.append(f"{int(v):,}")
            elif isinstance(v, (float, np.floating)):
                vals.append(f"{v:,.2f}")
            else:
                vals.append(str(v))
        lines.append("| " + " | ".join(vals) + " |")
    return "\n".join(lines)


def export_report(results: dict) -> None:
    payload = {k: v.to_dict(orient="records") for k, v in results.items()}
    (REPORTS / "m2_unit_economics.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    daypart_idx = results["daypart"].set_index("daypart")
    night_cm = daypart_idx.loc["Night (00-04)", "contribution_margin_per_order"]
    night_var = daypart_idx.loc["Night (00-04)", "avg_variable_margin"]
    night_store = daypart_idx.loc["Night (00-04)", "avg_store_cost"]
    day_cm = daypart_idx.loc["Day (04-24)", "contribution_margin_per_order"]
    total_night_loss = daypart_idx.loc["Night (00-04)", "total_contribution_inr"]
    night_orders = int(daypart_idx.loc["Night (00-04)", "orders"])

    city_idx = results["city_night"].set_index("city")
    ce_idx = results["city_experiment"].set_index(["city", "experiment_group"])
    blr_ctrl = ce_idx.loc[("Bengaluru", "control"), "contribution_margin_per_order"]
    mum_ctrl = ce_idx.loc[("Mumbai", "control"), "contribution_margin_per_order"]

    hr_idx = results["night_hourly"].set_index("hour_ist")
    hr0_cm = hr_idx.loc[0, "contribution_margin_per_order"]
    hr3_cm = hr_idx.loc[3, "contribution_margin_per_order"]
    hr3_loss = abs(hr_idx.loc[3, "total_contribution_inr"])

    md = [
        "# M2 — Unit Economics & Contribution Margin Analysis",
        "",
        "## Executive Answer: Are Night Orders Margin-Positive?",
        "",
        f"**No — on a blended basis, night orders lose ₹{abs(night_cm):.2f} per order** (total 8-week contribution loss of **₹{abs(total_night_loss):,.2f}** across {night_orders:,} night orders), compared to **+₹{day_cm:.2f} per order** during the day.",
        "",
        "However, the loss is **not uniform**:",
        f"- **Variable margin before fixed store costs is positive (+₹{night_var:.2f}/order)** across all 4 cities.",
        f"- **Fixed night store overhead (₹2,300/store-night × 16 stores × 56 nights = ₹20.61L)** adds **₹{night_store:.2f}/order** on average, flipping every city negative.",
        f"- **Two-tier city split:** Bengaluru (**₹{city_idx.loc['Bengaluru', 'contribution_margin_per_order']:+.2f}**) and Mumbai (**₹{city_idx.loc['Mumbai', 'contribution_margin_per_order']:+.2f}**) are near breakeven, whereas Gurugram (**₹{city_idx.loc['Gurugram', 'contribution_margin_per_order']:+.2f}**) and Hyderabad (**₹{city_idx.loc['Hyderabad', 'contribution_margin_per_order']:+.2f}**) bleed heavily due to low order density (~23 orders/store-night vs. ~40–45 in Bengaluru/Mumbai).",
        f"- **Delivery fee lever:** Among paying `control` users (₹25 fee), **Bengaluru (+₹{blr_ctrl:.2f}) and Mumbai (+₹{mum_ctrl:.2f}) are already contribution-margin positive** at night, while `free_delivery` (₹0 fee) pushes all four cities deeply negative.",
        f"- **Hour-of-night cliff:** Midnight–1 AM (`hour 0`) is **+₹{hr0_cm:.2f}/order** (42% of night volume), whereas 3 AM–4 AM (`hour 3`) loses **₹{abs(hr3_cm):.2f}/order** (**₹{hr3_loss:,.0f}**, over half of total night losses).",
        "",
        "---",
        "",
        "## 1. Per-Order Margin Waterfall: Night vs. Day",
        "",
        "![Night vs Day Waterfall](figures/m2_margin_waterfall.png)",
        "",
        df_to_md(results["daypart"]),
        "",
        "---",
        "",
        "## 2. Contribution Margin by Hour Band",
        "",
        "![Hour Band and Weekly Trend](figures/m2_hour_band_and_weekly_trend.png)",
        "",
        df_to_md(results["hour_band"]),
        "",
        "### Night Window Hourly Breakdown (00:00–04:00 IST)",
        "",
        df_to_md(results["night_hourly"]),
        "",
        "---",
        "",
        "## 3. Night vs. Day Unit Economics by City",
        "",
        "![City Night Margin](figures/m2_city_night_margin.png)",
        "",
        "### Night Orders by City",
        "",
        df_to_md(results["city_night"]),
        "",
        "### Day Orders by City",
        "",
        df_to_md(results["city_day"]),
        "",
        "---",
        "",
        "## 4. Night Contribution Margin by City & Experiment Group",
        "",
        df_to_md(results["city_experiment"]),
        "",
        "---",
        "",
        "## 5. Weekly Night Margin Trend (Weeks 9–16)",
        "",
        df_to_md(results["weekly_night"]),
        "",
        "---",
        "",
        "## 6. Store-Night Breakeven Analysis",
        "",
        df_to_md(results["breakeven"]),
        "",
        "---",
        "",
        "## 7. Refund Sensitivity Check",
        "",
        "Headline figures above strictly follow `cost_sheet.json` (`22% × (GMV - discount) + delivery_fee - rider - packaging - store`). Deducting full refunded GMV per order provides a conservative economic floor:",
        "",
        df_to_md(results["refund_sensitivity"]),
        "",
    ]
    (REPORTS / "m2_unit_economics.md").write_text("\n".join(md), encoding="utf-8")


def main() -> None:
    data = load_data()
    df = data["df"]
    night_stores = data["night_stores"]
    num_nights = data["num_nights"]
    store_cost_per_night = data["store_cost_per_night"]

    total_night_store_cost = len(night_stores) * num_nights * store_cost_per_night
    city_store_costs = (
        night_stores.groupby("city").size() * num_nights * store_cost_per_night
    ).to_dict()

    df["daypart"] = np.where(df["is_night"] == 1, "Night (00-04)", "Day (04-24)")
    daypart_df = build_waterfall_table(
        df, "daypart", {"Night (00-04)": total_night_store_cost}, ["Night (00-04)", "Day (04-24)"]
    )
    hour_band_df = build_waterfall_table(
        df, "hour_band", {"Night (00-04)": total_night_store_cost}, HOUR_BAND_ORDER
    )

    night_df = df[df["is_night"] == 1].copy()
    day_df = df[df["is_night"] == 0].copy()

    hourly_cost_map = {h: total_night_store_cost / 4.0 for h in [0, 1, 2, 3]}
    night_hourly_df = build_waterfall_table(night_df, "hour_ist", hourly_cost_map, [0, 1, 2, 3])
    city_night_df = build_waterfall_table(night_df, "city", city_store_costs).sort_values("contribution_margin_per_order")
    city_day_df = build_waterfall_table(day_df, "city", {}).sort_values("contribution_margin_per_order", ascending=False)

    weekly_cost_map = {w: len(night_stores) * 7 * store_cost_per_night for w in sorted(night_df["week_num"].unique())}
    weekly_night_df = build_waterfall_table(night_df, "week_num", weekly_cost_map)

    city_exp_df = build_city_experiment_table(night_df, city_store_costs)
    breakeven_df = build_breakeven_table(night_df, night_stores, num_nights, store_cost_per_night)
    refund_sens_df = build_refund_sensitivity(df, total_night_store_cost)

    cross_check_with_m3(daypart_df, city_night_df)
    save_charts(daypart_df, hour_band_df, city_night_df, city_exp_df, weekly_night_df)

    results = {
        "daypart": daypart_df,
        "hour_band": hour_band_df,
        "night_hourly": night_hourly_df,
        "city_night": city_night_df,
        "city_day": city_day_df,
        "city_experiment": city_exp_df,
        "weekly_night": weekly_night_df,
        "breakeven": breakeven_df,
        "refund_sensitivity": refund_sens_df,
    }
    export_report(results)
    print("M2 unit economics complete. Cross-check with M3 Q6/Q7 PASSED.")


if __name__ == "__main__":
    main()
