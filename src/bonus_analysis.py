from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"
FIGURES.mkdir(parents=True, exist_ok=True)


def run_halo_did(orders: pd.DataFrame, customers: pd.DataFrame) -> dict:
    pre_day = orders[(orders["since_launch"] == 0) & (orders["is_night"] == 0)]
    post_day = orders[(orders["since_launch"] == 1) & (orders["is_night"] == 0)]
    post_night = orders[(orders["since_launch"] == 1) & (orders["is_night"] == 1)]

    night_users = set(post_night["customer_id"].unique())

    pre_u = pre_day.groupby("customer_id").agg(pre_day_orders=("order_id", "count"), pre_day_gmv=("gmv", "sum"))
    post_u = post_day.groupby("customer_id").agg(post_day_orders=("order_id", "count"), post_day_gmv=("gmv", "sum"))

    u = (
        customers[["customer_id", "city"]]
        .merge(pre_u, on="customer_id", how="left")
        .merge(post_u, on="customer_id", how="left")
        .fillna(0.0)
    )
    u["is_night_user"] = u["customer_id"].isin(night_users).astype(int)
    u["delta_day_orders"] = u["post_day_orders"] - u["pre_day_orders"]
    u["delta_day_gmv"] = u["post_day_gmv"] - u["pre_day_gmv"]

    na = u[u["is_night_user"] == 1]
    do = u[u["is_night_user"] == 0]

    did_ord = float(na["delta_day_orders"].mean() - do["delta_day_orders"].mean())
    se_ord = float(np.sqrt(na["delta_day_orders"].var(ddof=1) / len(na) + do["delta_day_orders"].var(ddof=1) / len(do)))
    _, p_ord = stats.ttest_ind(na["delta_day_orders"], do["delta_day_orders"], equal_var=False)

    did_gmv = float(na["delta_day_gmv"].mean() - do["delta_day_gmv"].mean())
    se_gmv = float(np.sqrt(na["delta_day_gmv"].var(ddof=1) / len(na) + do["delta_day_gmv"].var(ddof=1) / len(do)))
    _, p_gmv = stats.ttest_ind(na["delta_day_gmv"], do["delta_day_gmv"], equal_var=False)

    summary_rows = [
        {
            "segment": "Night Adopters (>=1 night order)",
            "users": int(len(na)),
            "pre_day_orders_per_user": round(float(na["pre_day_orders"].mean()), 3),
            "post_day_orders_per_user": round(float(na["post_day_orders"].mean()), 3),
            "delta_day_orders": round(float(na["delta_day_orders"].mean()), 3),
            "pre_day_gmv_per_user": round(float(na["pre_day_gmv"].mean()), 2),
            "post_day_gmv_per_user": round(float(na["post_day_gmv"].mean()), 2),
            "delta_day_gmv": round(float(na["delta_day_gmv"].mean()), 2),
        },
        {
            "segment": "Day-Only Users (0 night orders)",
            "users": int(len(do)),
            "pre_day_orders_per_user": round(float(do["pre_day_orders"].mean()), 3),
            "post_day_orders_per_user": round(float(do["post_day_orders"].mean()), 3),
            "delta_day_orders": round(float(do["delta_day_orders"].mean()), 3),
            "pre_day_gmv_per_user": round(float(do["pre_day_gmv"].mean()), 2),
            "post_day_gmv_per_user": round(float(do["post_day_gmv"].mean()), 2),
            "delta_day_gmv": round(float(do["delta_day_gmv"].mean()), 2),
        },
    ]

    did_stats = {
        "did_day_orders_per_user": round(did_ord, 4),
        "did_day_orders_ci_low": round(did_ord - 1.96 * se_ord, 4),
        "did_day_orders_ci_high": round(did_ord + 1.96 * se_ord, 4),
        "did_day_orders_p_value": float(p_ord),
        "did_day_gmv_per_user": round(did_gmv, 2),
        "did_day_gmv_ci_low": round(did_gmv - 1.96 * se_gmv, 2),
        "did_day_gmv_ci_high": round(did_gmv + 1.96 * se_gmv, 2),
        "did_day_gmv_p_value": float(p_gmv),
    }
    return {"segments": summary_rows, "did": did_stats}


def fit_daily_forecast(daily_df: pd.DataFrame, horizon_days: int = 28) -> tuple[pd.DataFrame, dict]:
    df = daily_df.sort_values("date").reset_index(drop=True).copy()
    df["t"] = np.arange(len(df), dtype=float)
    df["dow"] = df["date"].dt.day_of_week

    def design_matrix(t_vals: np.ndarray, dow_vals: np.ndarray) -> np.ndarray:
        cols = [np.ones_like(t_vals), t_vals]
        for d in range(1, 7):
            cols.append((dow_vals == d).astype(float))
        return np.column_stack(cols)

    train_bt = df.iloc[:-14]
    test_bt = df.iloc[-14:]
    X_tr = design_matrix(train_bt["t"].to_numpy(), train_bt["dow"].to_numpy())
    beta_bt, _, _, _ = np.linalg.lstsq(X_tr, train_bt["orders"].to_numpy(dtype=float), rcond=None)
    X_te = design_matrix(test_bt["t"].to_numpy(), test_bt["dow"].to_numpy())
    pred_te = X_te @ beta_bt
    actual_te = test_bt["orders"].to_numpy(dtype=float)
    mape = float(np.mean(np.abs((actual_te - pred_te) / actual_te)) * 100.0)
    mae = float(np.mean(np.abs(actual_te - pred_te)))

    X_all = design_matrix(df["t"].to_numpy(), df["dow"].to_numpy())
    y_all = df["orders"].to_numpy(dtype=float)
    beta, _, _, _ = np.linalg.lstsq(X_all, y_all, rcond=None)
    fitted = X_all @ beta
    resid_std = float(np.std(y_all - fitted, ddof=X_all.shape[1]))

    future_dates = pd.date_range(df["date"].max() + pd.Timedelta(days=1), periods=horizon_days, freq="D")
    t_fut = np.arange(len(df), len(df) + horizon_days, dtype=float)
    dow_fut = future_dates.day_of_week.to_numpy()
    X_fut = design_matrix(t_fut, dow_fut)
    pred_fut = np.maximum(0.0, X_fut @ beta)

    fut_df = pd.DataFrame({
        "date": future_dates,
        "week_num": 17 + (np.arange(horizon_days) // 7),
        "predicted_orders": np.round(pred_fut, 1),
        "ci_low": np.round(np.maximum(0.0, pred_fut - 1.96 * resid_std), 1),
        "ci_high": np.round(pred_fut + 1.96 * resid_std, 1),
    })

    backtest = {
        "holdout_days": 14,
        "backtest_mae_orders_per_night": round(mae, 2),
        "backtest_mape_pct": round(mape, 2),
        "daily_trend_slope": round(float(beta[1]), 3),
        "residual_std": round(resid_std, 2),
    }
    return fut_df, backtest


def run_4week_forecast(orders: pd.DataFrame) -> dict:
    night = orders[(orders["since_launch"] == 1) & (orders["is_night"] == 1)].copy()
    night["date"] = pd.to_datetime(night["order_date_ist"])

    daily_total = night.groupby("date", as_index=False)["order_id"].count().rename(columns={"order_id": "orders"})
    fut_total, backtest = fit_daily_forecast(daily_total, horizon_days=28)

    weekly_actual = night.groupby("week_num", as_index=False)["order_id"].count().rename(columns={"order_id": "orders"})
    weekly_forecast = (
        fut_total.groupby("week_num", as_index=False)
        .agg(
            predicted_orders=("predicted_orders", "sum"),
            ci_low=("ci_low", "sum"),
            ci_high=("ci_high", "sum"),
        )
    )
    weekly_forecast["predicted_orders"] = weekly_forecast["predicted_orders"].round(0).astype(int)
    weekly_forecast["ci_low"] = weekly_forecast["ci_low"].round(0).astype(int)
    weekly_forecast["ci_high"] = weekly_forecast["ci_high"].round(0).astype(int)

    city_shares = night["city"].value_counts(normalize=True).to_dict()
    total_4w_pred = int(weekly_forecast["predicted_orders"].sum())
    city_4w = [
        {
            "city": city,
            "historical_share_pct": round(share * 100.0, 2),
            "forecast_4w_orders": int(round(total_4w_pred * share)),
            "forecast_orders_per_store_night": round((total_4w_pred * share) / (4 * 28), 2),
        }
        for city, share in sorted(city_shares.items())
    ]

    return {
        "backtest": backtest,
        "weekly_actual": weekly_actual,
        "weekly_forecast": weekly_forecast,
        "daily_actual": daily_total,
        "daily_forecast": fut_total,
        "city_4w": pd.DataFrame(city_4w),
    }


def save_charts(halo: dict, forecast: dict) -> None:
    plt.style.use("seaborn-v0_8-whitegrid")

    seg_df = pd.DataFrame(halo["segments"])
    fig, ax = plt.subplots(figsize=(8.2, 4.5))
    x = np.arange(2)
    w = 0.34
    ax.bar(x - w / 2, seg_df["pre_day_orders_per_user"], w, label="Pre-Launch (Weeks 1-8)", color="#4e79a7")
    ax.bar(x + w / 2, seg_df["post_day_orders_per_user"], w, label="Post-Launch (Weeks 9-16)", color="#f28e2b")
    ax.set_xticks(x)
    ax.set_xticklabels(["Night Adopters\n(>=1 night order)", "Day-Only Users\n(0 night orders)"])
    ax.set_ylabel("Daytime Orders per User")
    ax.set_title("Daytime Order Halo Effect (Difference-in-Differences)")
    ax.legend()
    for i, row in seg_df.iterrows():
        ax.text(i - w / 2, row["pre_day_orders_per_user"] + 0.08, f"{row['pre_day_orders_per_user']:.2f}", ha="center", fontsize=9)
        ax.text(i + w / 2, row["post_day_orders_per_user"] + 0.08, f"{row['post_day_orders_per_user']:.2f}", ha="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIGURES / "bonus_halo_did.png", dpi=150)
    plt.close(fig)

    wa = forecast["weekly_actual"]
    wf = forecast["weekly_forecast"]
    fig, ax = plt.subplots(figsize=(9.2, 4.5))
    ax.plot(wa["week_num"], wa["orders"], marker="o", linewidth=2, label="Actual Night Orders (Weeks 9-16)", color="#1f4e79")
    ax.plot(wf["week_num"], wf["predicted_orders"], marker="s", linestyle="--", linewidth=2, label="4-Week Forecast (Weeks 17-20)", color="#e15759")
    ax.fill_between(wf["week_num"], wf["ci_low"], wf["ci_high"], alpha=0.2, color="#e15759", label="95% Prediction Band")
    ax.set_xlabel("Week Number")
    ax.set_ylabel("Night Orders per Week")
    ax.set_title("4-Week Night Demand Forecast (Trend + Day-of-Week Model)")
    ax.legend()
    for w_n, v in zip(wf["week_num"], wf["predicted_orders"]):
        ax.text(w_n, v + 80, f"{v:,}", ha="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIGURES / "bonus_4w_forecast.png", dpi=150)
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


def export_report(halo: dict, forecast: dict) -> None:
    payload = {
        "halo": halo,
        "forecast_backtest": forecast["backtest"],
        "weekly_actual": forecast["weekly_actual"].to_dict(orient="records"),
        "weekly_forecast": forecast["weekly_forecast"].to_dict(orient="records"),
        "city_4w_forecast": forecast["city_4w"].to_dict(orient="records"),
    }
    (REPORTS / "bonus_analysis.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    d = halo["did"]
    bt = forecast["backtest"]
    tot_4w = int(forecast["weekly_forecast"]["predicted_orders"].sum())
    p_ord_str = "< 0.0001" if d["did_day_orders_p_value"] < 0.0001 else f"{d['did_day_orders_p_value']:.4f}"
    p_gmv_str = "< 0.0001" if d["did_day_gmv_p_value"] < 0.0001 else f"{d['did_day_gmv_p_value']:.4f}"

    md = [
        "# Bonus Analysis — Daytime Halo Effect & 4-Week Night Demand Forecast",
        "",
        "## Bonus 1: Do Night Users Order More During the Day Too?",
        "",
        f"Using a **Difference-in-Differences (DiD)** comparison across Pre-Launch (Weeks 1–8) vs. Post-Launch (Weeks 9–16) to control for baseline selection bias:",
        f"- **DiD Daytime Orders / User:** **{d['did_day_orders_per_user']:+.3f}** (95% CI: `{d['did_day_orders_ci_low']:+.3f}` to `{d['did_day_orders_ci_high']:+.3f}`, p = `{p_ord_str}`)",
        f"- **DiD Daytime GMV / User:** **₹{d['did_day_gmv_per_user']:+,.2f}** (95% CI: `₹{d['did_day_gmv_ci_low']:+,.2f}` to `₹{d['did_day_gmv_ci_high']:+,.2f}`, p = `{p_gmv_str}`)",
        "",
        "![Daytime Halo DiD](figures/bonus_halo_did.png)",
        "",
        df_to_md(pd.DataFrame(halo["segments"])),
        "",
        "---",
        "",
        "## Bonus 2: 4-Week Night Demand Forecast (Weeks 17–20)",
        "",
        f"- **Model:** Daily linear trend + day-of-week seasonality fit on the 56 post-launch nights (2026-09-28 to 2026-11-22).",
        f"- **2-Week Holdout Backtest (Weeks 15–16):** MAE = **{bt['backtest_mae_orders_per_night']:.2f} orders/night**, MAPE = **{bt['backtest_mape_pct']:.2f}%**.",
        f"- **Daily Trend Slope:** `{bt['daily_trend_slope']:+.3f}` orders/day (mild downward drift post-novelty).",
        f"- **Projected 4-Week Volume (Weeks 17–20):** **{tot_4w:,} night orders**.",
        "",
        "![4-Week Night Demand Forecast](figures/bonus_4w_forecast.png)",
        "",
        "### Weekly Forecast (Weeks 17–20)",
        "",
        df_to_md(forecast["weekly_forecast"]),
        "",
        "### City-Level 4-Week Forecast",
        "",
        df_to_md(forecast["city_4w"]),
        "",
    ]
    (REPORTS / "bonus_analysis.md").write_text("\n".join(md), encoding="utf-8")


def main() -> None:
    orders = pd.read_csv(CLEAN / "orders_delivered.csv")
    customers = pd.read_csv(CLEAN / "customers.csv")

    halo = run_halo_did(orders, customers)
    forecast = run_4week_forecast(orders)
    save_charts(halo, forecast)
    export_report(halo, forecast)
    print("Bonus analysis complete. Exported reports/bonus_analysis.md & .json.")


if __name__ == "__main__":
    main()
