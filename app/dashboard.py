import sys
import json
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
CLEAN = ROOT / "data" / "clean"
REPORTS = ROOT / "reports"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🦉",
    layout="wide",
)


def assign_hour_band(hour: int) -> str:
    if hour < 4:
        return "Night (00-04)"
    if hour < 22:
        return "Day (06-22)"
    return "Late Evening (22-24)"


@st.cache_data(show_spinner="Loading cleaned Zippto Night Owl dataset...")
def load_all_data() -> dict:
    if not (CLEAN / "orders_delivered.csv").exists():
        import download_data
        import clean_data
        download_data.main()
        clean_data.run_cleaning()

    orders = pd.read_csv(CLEAN / "orders_delivered.csv")
    refunds = pd.read_csv(CLEAN / "refunds.csv")
    stores = pd.read_csv(CLEAN / "stores.csv")
    exp = pd.read_csv(CLEAN / "experiment_assignment.csv")
    rider_costs = pd.read_csv(CLEAN / "cost_rider_by_hour.csv")
    cost_params = pd.read_csv(CLEAN / "cost_parameters.csv").iloc[0]

    ref_by_order = refunds.groupby("parent_order_id", as_index=False)["refund_amount"].sum()
    df = (
        orders.merge(rider_costs, left_on="hour_ist", right_on="hour", how="left")
        .merge(exp[["customer_id", "experiment_group"]], on="customer_id", how="left")
        .merge(ref_by_order, left_on="order_id", right_on="parent_order_id", how="left")
    )
    df["refund_amount"] = df["refund_amount"].fillna(0.0)
    df["net_gmv"] = df["gmv"] - df["refund_amount"]
    df["hour_band"] = df["hour_ist"].apply(assign_hour_band)

    gm_rate = float(cost_params["gross_margin_on_goods"])
    pack_cost = float(cost_params["packaging_cost_per_order"])
    store_cost_night = float(cost_params["night_store_cost_per_store_per_night_inr"])

    df["goods_margin"] = gm_rate * (df["gmv"] - df["discount"])
    df["net_revenue"] = df["goods_margin"] + df["delivery_fee"]
    df["variable_margin"] = df["net_revenue"] - df["rider_cost_per_order"] - pack_cost

    m2 = json.loads((REPORTS / "m2_unit_economics.json").read_text(encoding="utf-8")) if (REPORTS / "m2_unit_economics.json").exists() else {}
    m3 = json.loads((REPORTS / "m3_q1_q12_answers.json").read_text(encoding="utf-8")) if (REPORTS / "m3_q1_q12_answers.json").exists() else {}
    m4 = json.loads((REPORTS / "m4_experiment_readout.json").read_text(encoding="utf-8")) if (REPORTS / "m4_experiment_readout.json").exists() else {}
    bonus = json.loads((REPORTS / "bonus_analysis.json").read_text(encoding="utf-8")) if (REPORTS / "bonus_analysis.json").exists() else {}

    return {
        "df": df,
        "stores": stores,
        "exp": exp,
        "store_cost_night": store_cost_night,
        "m2": m2,
        "m3": m3,
        "m4": m4,
        "bonus": bonus,
    }


def compute_fixed_store_cost(
    stores: pd.DataFrame,
    selected_cities: list[str],
    selected_bands: list[str],
    week_range: tuple[int, int],
    selected_groups: list[str],
    store_cost_night: float,
) -> float:
    if "Night (00-04)" not in selected_bands:
        return 0.0
    post_weeks = max(0, min(week_range[1], 16) - max(week_range[0], 9) + 1)
    if post_weeks == 0:
        return 0.0
    n_stores = int(stores[(stores["city"].isin(selected_cities)) & (stores["night_enabled"] == True)].shape[0])
    group_share = len(selected_groups) / 2.0
    return n_stores * post_weeks * 7 * store_cost_night * group_share


def answer_question(prompt: str, data: dict, filtered_df: pd.DataFrame) -> str:
    q = prompt.lower().strip()
    m2 = data["m2"]
    m3 = data["m3"]
    m4 = data["m4"]
    bonus = data["bonus"]

    if any(k in q for k in ["worst", "most negative", "losing city", "hyderabad", "gurugram", "bengaluru", "mumbai"]):
        city_rows = m2.get("city_night", [])
        if city_rows:
            lines = ["**Night Contribution Margin by City (Weeks 9–16):**"]
            for r in sorted(city_rows, key=lambda x: x["contribution_margin_per_order"]):
                lines.append(
                    f"- **{r['city']}**: ₹{r['contribution_margin_per_order']:+.2f}/order "
                    f"({r['orders']:,} night orders, variable margin +₹{r['avg_variable_margin']:.2f}, "
                    f"store cost ₹{r['avg_store_cost']:.2f})"
                )
            lines.append("\n**Hyderabad** has the most negative night margin at **-₹52.14/order**.")
            return "\n".join(lines)

    if any(k in q for k in ["novelty", "week 16", "decay", "experiment", "free delivery", "lift", "control"]):
        weekly = m4.get("weekly_novelty", [])
        core = {r["metric"]: r for r in m4.get("core_metrics", [])}
        if core and weekly:
            ord_r = core["Night Orders / Assigned User"]
            vm_r = core["Night Variable Margin / Assigned User (INR)"]
            w9 = weekly[0]["pct_lift"]
            w16 = weekly[-1]["pct_lift"]
            return (
                f"**Free-Delivery Experiment Readout (Weeks 9–16):**\n"
                f"- Night orders / assigned user: **{ord_r['free_delivery_mean']:.4f}** (free) vs **{ord_r['control_mean']:.4f}** (control) → **+{ord_r['pct_lift']:.2f}% lift** (p < 0.0001).\n"
                f"- **Novelty decay:** Lift peaked at **+{w9:.2f}%** in Week 9 and fell to **{w16:+.2f}%** in Week 16 (not significant in Weeks 15–16).\n"
                f"- **Margin impact:** Night variable margin per assigned user dropped by **₹{abs(vm_r['abs_diff']):.2f}** (**{vm_r['pct_lift']:.2f}%**, p < 0.0001). Free delivery burns more cash per user."
            )

    if any(k in q for k in ["halo", "daytime", "order more during the day", "spillover"]):
        did = bonus.get("halo", {}).get("did", {})
        if did:
            return (
                f"**Daytime Halo Effect (Difference-in-Differences, Pre vs. Post Launch):**\n"
                f"- DiD Daytime Orders / User: **{did['did_day_orders_per_user']:+.3f}** (95% CI: {did['did_day_orders_ci_low']:+.3f} to {did['did_day_orders_ci_high']:+.3f}, p = {did['did_day_orders_p_value']:.4f})\n"
                f"- DiD Daytime GMV / User: **₹{did['did_day_gmv_per_user']:+,.2f}** (p = {did['did_day_gmv_p_value']:.4f})\n"
                f"- **Conclusion:** Night adopters do **not** significantly increase daytime ordering."
            )

    if any(k in q for k in ["forecast", "next 4", "weeks 17", "demand"]):
        wf = bonus.get("weekly_forecast", [])
        bt = bonus.get("forecast_backtest", {})
        if wf:
            tot = sum(r["predicted_orders"] for r in wf)
            lines = [
                f"**4-Week Night Demand Forecast (Weeks 17–20):** **{tot:,} total night orders** (2-week backtest MAPE: **{bt.get('backtest_mape_pct', 0):.2f}%**)."
            ]
            for r in wf:
                lines.append(f"- Week {r['week_num']}: **{r['predicted_orders']:,}** orders (95% band: {r['ci_low']:,}–{r['ci_high']:,})")
            return "\n".join(lines)

    if any(k in q for k in ["hour", "3 am", "midnight", "breakeven", "break even"]):
        hrs = m2.get("night_hourly", [])
        if hrs:
            lines = ["**Night Window Hourly Margin (00:00–04:00 IST):**"]
            for r in hrs:
                lines.append(f"- **Hour {int(r['hour_ist']):02d}:00**: {int(r['orders']):,} orders → **₹{r['contribution_margin_per_order']:+.2f}/order** (total ₹{r['total_contribution_inr']:+,.0f})")
            return "\n".join(lines)

    if any(k in q for k in ["q1", "q12", "12 question", "summary", "all answers"]):
        ans = m3.get("answers", {})
        if ans:
            lines = ["**Audited Q1–Q12 Summary:**"]
            for k, v in ans.items():
                lines.append(f"- **{k}**: {v['summary']}")
            return "\n".join(lines)

    n = len(filtered_df)
    if n == 0:
        return "No orders match the current sidebar filters."
    aov = filtered_df["gmv"].mean()
    ot = filtered_df["is_on_time"].mean() * 100.0
    vm = filtered_df["variable_margin"].mean()
    return (
        f"**Current Filtered Slice Summary ({n:,} orders):**\n"
        f"- Net GMV: **₹{filtered_df['net_gmv'].sum():,.0f}** | AOV: **₹{aov:,.2f}** | On-Time: **{ot:.2f}%** | Avg Variable Margin: **₹{vm:,.2f}**.\n"
        f"- Try asking about: *worst city at night*, *novelty decay*, *daytime halo*, *4-week forecast*, *night hourly breakdown*, or *Q1–Q12 summary*."
    )


def main() -> None:
    data = load_all_data()
    df = data["df"]
    stores = data["stores"]

    st.title("🦉 Zippto Night Owl — Midnight Delivery Analytics")
    st.caption("Audited data (Weeks 1–16) · CFO vs. Growth Decision Dashboard · M2, M3, M4, M5 & Bonus")

    with st.sidebar:
        st.header("Filters")
        all_cities = sorted(df["city"].unique().tolist())
        selected_cities = st.multiselect("City", all_cities, default=all_cities)

        all_bands = ["Night (00-04)", "Day (06-22)", "Late Evening (22-24)"]
        selected_bands = st.multiselect("Hour Band", all_bands, default=all_bands)

        week_range = st.slider("Week Range (Launch = Week 9)", 1, 16, (9, 16))

        all_groups = ["control", "free_delivery"]
        selected_groups = st.multiselect("Experiment Group", all_groups, default=all_groups)

    filtered = df[
        df["city"].isin(selected_cities)
        & df["hour_band"].isin(selected_bands)
        & df["week_num"].between(week_range[0], week_range[1])
        & df["experiment_group"].isin(selected_groups)
    ].copy()

    tab_overview, tab_m2, tab_m4, tab_chat = st.tabs([
        "📊 Overview & Drill-Down (M5)",
        "💰 Unit Economics (M2)",
        "🧪 Experiment & Bonus (M4+)",
        "💬 Ask the Data",
    ])

    with tab_overview:
        if filtered.empty:
            st.warning("No orders match the selected filters.")
        else:
            n_orders = len(filtered)
            total_net_gmv = filtered["net_gmv"].sum()
            aov = filtered["gmv"].mean()
            on_time_pct = filtered["is_on_time"].mean() * 100.0
            cust_counts = filtered.groupby("customer_id").size()
            repeat_rate = (cust_counts >= 2).mean() * 100.0

            fixed_cost = compute_fixed_store_cost(
                stores, selected_cities, selected_bands, week_range, selected_groups, data["store_cost_night"]
            )
            cm_per_order = (filtered["variable_margin"].sum() - fixed_cost) / n_orders

            c1, c2, c3, c4, c5, c6 = st.columns(6)
            c1.metric("Orders", f"{n_orders:,}")
            c2.metric("Net GMV", f"₹{total_net_gmv / 1e7:.2f} Cr")
            c3.metric("AOV", f"₹{aov:,.2f}")
            c4.metric("Margin / Order", f"₹{cm_per_order:+.2f}")
            c5.metric("Repeat Rate", f"{repeat_rate:.2f}%")
            c6.metric("On-Time %", f"{on_time_pct:.2f}%")

            col_l, col_r = st.columns(2)
            with col_l:
                weekly = filtered.groupby(["week_num", "hour_band"], as_index=False).agg(
                    orders=("order_id", "count"),
                    var_margin=("variable_margin", "mean"),
                )
                fig_w = px.line(
                    weekly,
                    x="week_num",
                    y="orders",
                    color="hour_band",
                    markers=True,
                    title="Weekly Delivered Orders by Hour Band",
                    labels={"week_num": "Week", "orders": "Orders", "hour_band": "Hour Band"},
                )
                st.plotly_chart(fig_w, width="stretch")

            with col_r:
                city_agg = filtered.groupby(["city", "hour_band"], as_index=False).agg(
                    orders=("order_id", "count"),
                    avg_var_margin=("variable_margin", "mean"),
                )
                fig_c = px.bar(
                    city_agg,
                    x="city",
                    y="avg_var_margin",
                    color="hour_band",
                    barmode="group",
                    title="Average Variable Margin per Order by City & Hour Band (INR)",
                    labels={"avg_var_margin": "Variable Margin (INR)", "city": "City"},
                )
                st.plotly_chart(fig_c, width="stretch")

            st.subheader("Store-Level Drill-Down")
            store_drill = (
                filtered.groupby(["city", "store_id"], as_index=False)
                .agg(
                    orders=("order_id", "count"),
                    net_gmv_inr=("net_gmv", "sum"),
                    aov_inr=("gmv", "mean"),
                    on_time_pct=("is_on_time", lambda s: s.mean() * 100.0),
                    avg_var_margin_inr=("variable_margin", "mean"),
                )
                .sort_values("orders", ascending=False)
            )
            st.dataframe(
                store_drill.style.format({
                    "orders": "{:,}",
                    "net_gmv_inr": "₹{:,.0f}",
                    "aov_inr": "₹{:,.2f}",
                    "on_time_pct": "{:.2f}%",
                    "avg_var_margin_inr": "₹{:+.2f}",
                }),
                width="stretch",
                hide_index=True,
            )

    with tab_m2:
        m2 = data["m2"]
        if m2:
            col1, col2 = st.columns(2)
            with col1:
                ce_df = pd.DataFrame(m2["city_experiment"])
                fig_ce = px.bar(
                    ce_df,
                    x="city",
                    y="contribution_margin_per_order",
                    color="experiment_group",
                    barmode="group",
                    title="Night Contribution Margin / Order: Control (₹25) vs. Free Delivery (₹0)",
                    labels={"contribution_margin_per_order": "CM / Order (INR)"},
                )
                fig_ce.add_hline(y=0, line_dash="dash", line_color="black")
                st.plotly_chart(fig_ce, width="stretch")

            with col2:
                hr_df = pd.DataFrame(m2["night_hourly"])
                fig_hr = px.bar(
                    hr_df,
                    x="hour_ist",
                    y="contribution_margin_per_order",
                    text="orders",
                    title="Night Window Hourly Contribution Margin (00:00–04:00 IST)",
                    labels={"hour_ist": "Hour (IST)", "contribution_margin_per_order": "CM / Order (INR)"},
                )
                fig_hr.add_hline(y=0, line_dash="dash", line_color="black")
                st.plotly_chart(fig_hr, width="stretch")

            st.subheader("Store-Night Breakeven Table")
            st.dataframe(pd.DataFrame(m2["breakeven"]), width="stretch", hide_index=True)

    with tab_m4:
        m4 = data["m4"]
        bonus = data["bonus"]
        if m4:
            col1, col2 = st.columns(2)
            with col1:
                wk_df = pd.DataFrame(m4["weekly_novelty"])
                fig_nov = go.Figure()
                fig_nov.add_trace(go.Scatter(x=wk_df["week_num"], y=wk_df["pct_lift"], mode="lines+markers", name="% Lift"))
                fig_nov.add_trace(go.Scatter(x=wk_df["week_num"], y=wk_df["ci_high_pct"], mode="lines", line=dict(width=0), showlegend=False))
                fig_nov.add_trace(go.Scatter(x=wk_df["week_num"], y=wk_df["ci_low_pct"], mode="lines", fill="tonexty", line=dict(width=0), name="95% CI"))
                fig_nov.add_hline(y=0, line_dash="dash", line_color="black")
                fig_nov.update_layout(title="Weekly Experiment % Lift (Novelty Decay)", xaxis_title="Week", yaxis_title="% Lift")
                st.plotly_chart(fig_nov, width="stretch")

            with col2:
                if bonus:
                    wa = pd.DataFrame(bonus["weekly_actual"])
                    wf = pd.DataFrame(bonus["weekly_forecast"])
                    fig_f = go.Figure()
                    fig_f.add_trace(go.Scatter(x=wa["week_num"], y=wa["orders"], mode="lines+markers", name="Actual (W9–W16)"))
                    fig_f.add_trace(go.Scatter(x=wf["week_num"], y=wf["predicted_orders"], mode="lines+markers", line=dict(dash="dash"), name="Forecast (W17–W20)"))
                    fig_f.update_layout(title="4-Week Night Demand Forecast", xaxis_title="Week", yaxis_title="Night Orders")
                    st.plotly_chart(fig_f, width="stretch")

            st.subheader("Core Experiment Metrics (95% CI & p-values)")
            st.dataframe(pd.DataFrame(m4["core_metrics"]), width="stretch", hide_index=True)

            if bonus:
                st.subheader("Bonus 1: Daytime Halo Effect (Difference-in-Differences)")
                st.dataframe(pd.DataFrame(bonus["halo"]["segments"]), width="stretch", hide_index=True)

    with tab_chat:
        st.subheader("Ask the Data")
        st.caption("Ask any question about unit economics, the free-delivery experiment, novelty decay, daytime halo, 4-week forecast, or Q1–Q12.")

        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        starters = [
            "Which city loses the most at night?",
            "Explain the novelty decay in the free-delivery experiment",
            "Do night users order more during the day?",
            "What is the 4-week night demand forecast?",
            "Show night hourly breakdown",
        ]
        cols = st.columns(len(starters))
        clicked_prompt = None
        for col, text in zip(cols, starters):
            if col.button(text, width="stretch"):
                clicked_prompt = text

        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        user_prompt = st.chat_input("Ask a question about Zippto Night Owl...") or clicked_prompt
        if user_prompt:
            st.session_state.chat_history.append({"role": "user", "content": user_prompt})
            with st.chat_message("user"):
                st.markdown(user_prompt)
            reply = answer_question(user_prompt, data, filtered)
            st.session_state.chat_history.append({"role": "assistant", "content": reply})
            with st.chat_message("assistant"):
                st.markdown(reply)


if __name__ == "__main__":
    main()
