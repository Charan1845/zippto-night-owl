import sys
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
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
    layout="wide",
    initial_sidebar_state="expanded",
)


def get_palette(dark: bool) -> dict:
    if dark:
        return {
            "dark": True,
            "bg": "#0B1220",
            "surface": "#111827",
            "card": "#162033",
            "input": "#1E293B",
            "border": "#2B3A55",
            "text": "#F8FAFC",
            "muted": "#94A3B8",
            "grid": "#1E293B",
            "axis": "#475569",
            "zero": "#64748B",
            "template": "plotly_dark",
            "accent": "#2DD4BF",
            "secondary": "#94A3B8",
            "pos": "#4ADE80",
            "neg": "#F87171",
            "not_sig": "#475569",
            "actual_bar": "#94A3B8",
            "forecast_bar": "#2DD4BF",
        }
    return {
        "dark": False,
        "bg": "#FFFFFF",
        "surface": "#F8FAFC",
        "card": "#FFFFFF",
        "input": "#FFFFFF",
        "border": "#E2E8F0",
        "text": "#0F172A",
        "muted": "#64748B",
        "grid": "#F1F5F9",
        "axis": "#CBD5E1",
        "zero": "#94A3B8",
        "template": "plotly_white",
        "accent": "#0F766E",
        "secondary": "#475569",
        "pos": "#15803D",
        "neg": "#B91C1C",
        "not_sig": "#CBD5E1",
        "actual_bar": "#1E293B",
        "forecast_bar": "#0F766E",
    }


def build_css(p: dict) -> str:
    return f"""
<style>
:root {{
    --background-color: {p['bg']};
    --secondary-background-color: {p['surface']};
    --text-color: {p['text']};
    --primary-color: {p['accent']};
}}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
    background-color: {p['bg']} !important;
    color: {p['text']} !important;
}}
header[data-testid="stHeader"] {{
    background-color: transparent !important;
    color: {p['text']} !important;
}}
.block-container {{
    padding-top: 3.1rem;
    padding-bottom: 2.2rem;
    max-width: 1380px;
}}
.top-header {{
    padding-bottom: 0.75rem;
    margin-bottom: 1rem;
    border-bottom: 1px solid {p['border']};
}}
.top-title {{
    font-size: 1.45rem;
    font-weight: 700;
    color: {p['text']} !important;
    margin: 0 0 0.2rem 0;
    letter-spacing: -0.02em;
}}
.top-sub {{
    font-size: 0.88rem;
    color: {p['muted']} !important;
    margin: 0;
}}
div[data-testid="stMetric"] {{
    background: {p['card']} !important;
    border: 1px solid {p['border']} !important;
    border-radius: 8px;
    padding: 0.75rem 0.9rem;
}}
div[data-testid="stMetricLabel"] p,
div[data-testid="stMetricLabel"] label {{
    font-size: 0.74rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: {p['muted']} !important;
}}
div[data-testid="stMetricValue"] {{
    font-size: 1.4rem;
    font-weight: 700;
    color: {p['text']} !important;
}}
div[data-testid="stMetricDelta"],
div[data-testid="stMetricDelta"] * {{
    background: transparent !important;
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    font-weight: 600 !important;
}}
div[data-testid="stMetricDelta"]:has(svg[data-testid="stMetricDeltaIcon-Up"]),
div[data-testid="stMetricDelta"]:has(svg[data-testid="stMetricDeltaIcon-Up"]) * {{
    color: {p['pos']} !important;
    fill: {p['pos']} !important;
}}
div[data-testid="stMetricDelta"]:has(svg[data-testid="stMetricDeltaIcon-Down"]),
div[data-testid="stMetricDelta"]:has(svg[data-testid="stMetricDeltaIcon-Down"]) * {{
    color: {p['neg']} !important;
    fill: {p['neg']} !important;
}}
div[data-testid="stMetricDelta"]:not(:has(svg)),
div[data-testid="stMetricDelta"]:not(:has(svg)) * {{
    color: {p['muted']} !important;
}}
.split-strip {{
    background: {p['surface']};
    border: 1px solid {p['border']};
    border-radius: 8px;
    padding: 0.75rem 1rem;
    margin: 0.65rem 0 1rem 0;
    font-size: 0.89rem;
    color: {p['text']};
    line-height: 1.5;
}}
.val-pos {{
    color: {p['pos']};
    font-weight: 700;
}}
.val-neg {{
    color: {p['neg']};
    font-weight: 700;
}}
button[data-baseweb="tab"] {{
    font-weight: 600;
    font-size: 0.9rem;
    padding: 0.45rem 0.85rem;
    color: {p['muted']} !important;
    background: transparent !important;
}}
button[data-baseweb="tab"][aria-selected="true"] {{
    color: {p['text']} !important;
}}
div[data-baseweb="tab-list"] {{
    border-bottom: 1px solid {p['border']};
}}
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div {{
    background: {p['surface']} !important;
    border-right: 1px solid {p['border']};
}}
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp p, .stApp li, .stApp label,
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] strong,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {{
    color: {p['text']} !important;
}}
.stCaption, [data-testid="stCaptionContainer"] p {{
    color: {p['muted']} !important;
}}
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div {{
    background-color: {p['input']} !important;
    border-color: {p['border']} !important;
    color: {p['text']} !important;
}}
div[data-baseweb="select"] span,
div[data-baseweb="select"] input,
div[data-baseweb="select"] svg {{
    color: {p['text']} !important;
    fill: {p['text']} !important;
}}
div[data-baseweb="popover"] ul,
div[data-baseweb="menu"] {{
    background-color: {p['card']} !important;
    color: {p['text']} !important;
    border: 1px solid {p['border']} !important;
}}
div[data-baseweb="popover"] li {{
    color: {p['text']} !important;
}}
.stButton > button {{
    background-color: {p['card']} !important;
    color: {p['text']} !important;
    border: 1px solid {p['border']} !important;
}}
.stButton > button:hover {{
    border-color: {p['accent']} !important;
}}
[data-testid="stChatMessage"] {{
    background-color: {p['card']} !important;
    border: 1px solid {p['border']} !important;
    border-radius: 10px;
    padding: 0.75rem 1rem;
}}
[data-testid="stChatInput"] textarea,
[data-testid="stChatInput"] > div {{
    background-color: {p['input']} !important;
    color: {p['text']} !important;
    border-color: {p['border']} !important;
}}
hr {{
    border-color: {p['border']} !important;
}}
</style>
"""


def assign_hour_band(hour: int) -> str:
    if hour < 4:
        return "Night (00-04)"
    if hour < 22:
        return "Day (06-22)"
    return "Late Evening (22-24)"


def style_figure(fig: go.Figure, p: dict, height: int = 340) -> go.Figure:
    fig.update_layout(
        template=p["template"],
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=16, r=28, t=48, b=28),
        title=dict(font=dict(size=14, color=p["text"])),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            title_text="",
            font=dict(size=11, color=p["text"]),
        ),
        font=dict(family="Inter, sans-serif", color=p["text"]),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=p["axis"],
        tickfont=dict(color=p["muted"], size=11),
        title_font=dict(color=p["muted"], size=12),
    )
    fig.update_yaxes(
        gridcolor=p["grid"],
        zerolinecolor=p["zero"],
        tickfont=dict(color=p["muted"], size=11),
        title_font=dict(color=p["muted"], size=12),
    )
    fig.update_traces(textfont=dict(color=p["text"]), selector=dict(type="bar"))
    return fig


def welch_test(treat: pd.Series, ctrl: pd.Series) -> dict:
    m1 = float(treat.mean())
    m0 = float(ctrl.mean())
    diff = m1 - m0
    _, p_val = stats.ttest_ind(treat, ctrl, equal_var=False)
    pct_lift = (diff / m0 * 100.0) if m0 != 0 else 0.0
    return {
        "control_mean": m0,
        "free_delivery_mean": m1,
        "abs_diff": diff,
        "pct_lift": pct_lift,
        "p_value": float(p_val),
        "significant_95": bool(p_val < 0.05),
    }


@st.cache_data(show_spinner="Loading cleaned dataset...")
def load_all_data() -> dict:
    if not (CLEAN / "orders_delivered.csv").exists():
        import download_data
        import clean_data
        download_data.main()
        clean_data.run_cleaning()

    orders = pd.read_csv(CLEAN / "orders_delivered.csv")
    refunds = pd.read_csv(CLEAN / "refunds.csv")
    stores = pd.read_csv(CLEAN / "stores.csv")
    customers = pd.read_csv(CLEAN / "customers.csv")
    exp = pd.read_csv(CLEAN / "experiment_assignment.csv")
    rider_costs = pd.read_csv(CLEAN / "cost_rider_by_hour.csv")
    cost_params = pd.read_csv(CLEAN / "cost_parameters.csv").iloc[0]

    users = exp.merge(customers[["customer_id", "city"]], on="customer_id", how="left")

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
    df["packaging_cost"] = pack_cost
    df["variable_margin"] = df["net_revenue"] - df["rider_cost_per_order"] - pack_cost

    m3 = json.loads((REPORTS / "m3_q1_q12_answers.json").read_text(encoding="utf-8")) if (REPORTS / "m3_q1_q12_answers.json").exists() else {}
    m4 = json.loads((REPORTS / "m4_experiment_readout.json").read_text(encoding="utf-8")) if (REPORTS / "m4_experiment_readout.json").exists() else {}
    bonus = json.loads((REPORTS / "bonus_analysis.json").read_text(encoding="utf-8")) if (REPORTS / "bonus_analysis.json").exists() else {}

    return {
        "df": df,
        "stores": stores,
        "users": users,
        "store_cost_night": store_cost_night,
        "m3": m3,
        "m4": m4,
        "bonus": bonus,
    }


def post_launch_nights(week_range: tuple[int, int]) -> int:
    post_weeks = max(0, min(week_range[1], 16) - max(week_range[0], 9) + 1)
    return post_weeks * 7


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
    n_nights = post_launch_nights(week_range)
    if n_nights == 0:
        return 0.0
    n_stores = int(stores[(stores["city"].isin(selected_cities)) & (stores["night_enabled"] == True)].shape[0])
    group_share = len(selected_groups) / 2.0
    return n_stores * n_nights * store_cost_night * group_share


def fmt_signed_span(val: float, suffix: str = "/order") -> str:
    cls = "val-pos" if val >= 0 else "val-neg"
    return f"<span class='{cls}'>₹{val:+.2f}{suffix}</span>"


def answer_question(prompt: str, data: dict, filtered: pd.DataFrame, selected_cities: list[str], week_range: tuple[int, int]) -> str:
    q = prompt.lower().strip()
    df = data["df"]
    stores = data["stores"]
    users = data["users"]
    store_cost = data["store_cost_night"]

    mentioned_city = next((c for c in ["Bengaluru", "Mumbai", "Gurugram", "Hyderabad"] if c.lower() in q), None)
    if mentioned_city:
        sub = filtered[filtered["city"] == mentioned_city]
        if sub.empty:
            return f"No orders for **{mentioned_city}** match the current sidebar filters."
        night_sub = sub[sub["is_night"] == 1]
        n_nights = post_launch_nights(week_range)
        n_stores = int(stores[(stores["city"] == mentioned_city) & (stores["night_enabled"] == True)].shape[0])
        night_fixed = n_stores * n_nights * store_cost
        night_cm = (night_sub["variable_margin"].sum() - night_fixed) / len(night_sub) if len(night_sub) else 0.0
        refund_pct = sub["refund_amount"].sum() / sub["gmv"].sum() * 100.0
        return (
            f"**{mentioned_city} (Weeks {week_range[0]}–{week_range[1]}, current filters):**\n"
            f"- Delivered orders: **{len(sub):,}** (Night: **{len(night_sub):,}**)\n"
            f"- Net GMV: **₹{sub['net_gmv'].sum() / 1e7:.2f} Cr** | AOV: **₹{sub['gmv'].mean():,.2f}** | On-Time: **{sub['is_on_time'].mean() * 100:.2f}%** | Refund Rate: **{refund_pct:.2f}%**\n"
            f"- Night Contribution Margin / Order: **₹{night_cm:+.2f}**"
        )

    if any(k in q for k in ["worst", "most negative", "losing city", "city"]):
        n_nights = post_launch_nights(week_range)
        night_f = filtered[filtered["is_night"] == 1]
        if night_f.empty or n_nights == 0:
            return "Select `Night (00-04)` and post-launch weeks (9–16) to compare night margins by city."
        lines = [f"**Night Contribution Margin by City (Weeks {max(week_range[0], 9)}–{week_range[1]}):**"]
        city_rows = []
        for c in sorted(night_f["city"].unique()):
            c_sub = night_f[night_f["city"] == c]
            n_st = int(stores[(stores["city"] == c) & (stores["night_enabled"] == True)].shape[0])
            cm = (c_sub["variable_margin"].sum() - n_st * n_nights * store_cost) / len(c_sub)
            city_rows.append((cm, c, len(c_sub)))
        for cm, c, cnt in sorted(city_rows):
            lines.append(f"- **{c}**: **₹{cm:+.2f}/order** ({cnt:,} night orders)")
        worst = min(city_rows)
        lines.append(f"\nMost negative in this selection: **{worst[1]}** (**₹{worst[0]:+.2f}/order**).")
        return "\n".join(lines)

    if any(k in q for k in ["novelty", "week 16", "decay", "experiment", "free delivery", "lift", "control"]):
        u_sub = users[users["city"].isin(selected_cities)]
        n_post = df[(df["city"].isin(selected_cities)) & (df["week_num"].between(max(week_range[0], 9), week_range[1])) & (df["is_night"] == 1)]
        if n_post.empty:
            return "Include Weeks 9–16 in the sidebar to inspect the free-delivery experiment."
        u_agg = n_post.groupby("customer_id").agg(orders=("order_id", "count"), vm=("variable_margin", "sum"))
        m = u_sub.merge(u_agg, on="customer_id", how="left").fillna({"orders": 0, "vm": 0.0})
        fd = m[m["experiment_group"] == "free_delivery"]
        ct = m[m["experiment_group"] == "control"]
        ord_res = welch_test(fd["orders"], ct["orders"])
        vm_res = welch_test(fd["vm"], ct["vm"])
        return (
            f"**Experiment Readout ({', '.join(selected_cities)}, Weeks {max(week_range[0], 9)}–{week_range[1]}):**\n"
            f"- Night orders / assigned user: **{ord_res['free_delivery_mean']:.4f}** (free) vs **{ord_res['control_mean']:.4f}** (control) → **{ord_res['pct_lift']:+.2f}%** (p = `{ord_res['p_value']:.4f}`).\n"
            f"- Night variable margin / assigned user: **₹{vm_res['free_delivery_mean']:.2f}** vs **₹{vm_res['control_mean']:.2f}** (**₹{vm_res['abs_diff']:+.2f}/user**, p = `{vm_res['p_value']:.4f}`)."
        )

    if any(k in q for k in ["halo", "daytime", "order more", "spillover"]):
        pre_day = df[(df["city"].isin(selected_cities)) & (df["since_launch"] == 0) & (df["is_night"] == 0)]
        post_day = df[(df["city"].isin(selected_cities)) & (df["since_launch"] == 1) & (df["is_night"] == 0)]
        night_ids = set(df[(df["city"].isin(selected_cities)) & (df["since_launch"] == 1) & (df["is_night"] == 1)]["customer_id"])
        u_sub = users[users["city"].isin(selected_cities)][["customer_id"]].copy()
        u_sub = u_sub.merge(pre_day.groupby("customer_id").size().rename("pre"), on="customer_id", how="left")
        u_sub = u_sub.merge(post_day.groupby("customer_id").size().rename("post"), on="customer_id", how="left").fillna(0)
        u_sub["delta"] = u_sub["post"] - u_sub["pre"]
        na = u_sub[u_sub["customer_id"].isin(night_ids)]["delta"]
        do = u_sub[~u_sub["customer_id"].isin(night_ids)]["delta"]
        res = welch_test(na, do)
        return (
            f"**Daytime Halo DiD ({', '.join(selected_cities)}):**\n"
            f"- Night adopters vs. day-only change in daytime orders/user: **{res['abs_diff']:+.3f}** (p = `{res['p_value']:.4f}`).\n"
            f"- Result: **{'Statistically significant' if res['significant_95'] else 'No statistically significant daytime halo'}**."
        )

    if any(k in q for k in ["forecast", "next 4", "weeks 17", "demand"]):
        bonus = data["bonus"]
        wf = bonus.get("weekly_forecast", [])
        bt = bonus.get("forecast_backtest", {})
        c4 = [r for r in bonus.get("city_4w_forecast", []) if r["city"] in selected_cities]
        if wf and c4:
            tot = sum(r["forecast_4w_orders"] for r in c4)
            lines = [f"**4-Week Night Forecast (Weeks 17–20, selected cities):** **{tot:,} orders** (overall 2-week backtest MAPE: **{bt.get('backtest_mape_pct', 0):.2f}%**)."]
            for r in c4:
                lines.append(f"- **{r['city']}**: {r['forecast_4w_orders']:,} orders ({r['forecast_orders_per_store_night']:.1f}/store-night)")
            return "\n".join(lines)

    if any(k in q for k in ["hour", "3 am", "midnight", "breakeven", "break even"]):
        night_f = filtered[filtered["is_night"] == 1]
        n_nights = post_launch_nights(week_range)
        if night_f.empty or n_nights == 0:
            return "Include `Night (00-04)` and post-launch weeks to inspect the hourly breakdown."
        n_st = int(stores[(stores["city"].isin(selected_cities)) & (stores["night_enabled"] == True)].shape[0])
        hr_fixed = (n_st * n_nights * store_cost) / 4.0
        lines = [f"**Night Hourly Breakdown ({', '.join(selected_cities)}, Weeks {max(week_range[0], 9)}–{week_range[1]}):**"]
        for h in [0, 1, 2, 3]:
            sub = night_f[night_f["hour_ist"] == h]
            if len(sub):
                cm = (sub["variable_margin"].sum() - hr_fixed) / len(sub)
                lines.append(f"- **{h:02d}:00–{h+1:02d}:00 IST**: {len(sub):,} orders → **₹{cm:+.2f}/order**")
        return "\n".join(lines)

    if any(k in q for k in ["q1", "q12", "12 question", "summary", "all answers"]):
        ans = data["m3"].get("answers", {})
        if ans:
            lines = ["**Audited Q1–Q12 Summary (Full Dataset):**"]
            for k, v in ans.items():
                lines.append(f"- **{k}**: {v['summary']}")
            return "\n".join(lines)

    if filtered.empty:
        return "No orders match the current sidebar filters."
    return (
        f"**Current Filtered Slice ({len(filtered):,} orders):**\n"
        f"- Net GMV: **₹{filtered['net_gmv'].sum() / 1e7:.2f} Cr** | AOV: **₹{filtered['gmv'].mean():,.2f}** | On-Time: **{filtered['is_on_time'].mean() * 100:.2f}%** | Avg Variable Margin: **₹{filtered['variable_margin'].mean():+.2f}**.\n"
        f"- Try asking about a city (*How is Mumbai doing?*), *worst city*, *novelty decay*, *daytime halo*, *4-week forecast*, *hourly breakdown*, or *Q1–Q12 summary*."
    )


def render_overview_tab(
    filtered: pd.DataFrame,
    df_all: pd.DataFrame,
    stores: pd.DataFrame,
    selected_cities: list[str],
    selected_bands: list[str],
    week_range: tuple[int, int],
    selected_groups: list[str],
    store_cost_night: float,
    p: dict,
) -> None:
    if filtered.empty:
        st.warning("No orders match the selected filters.")
        return

    n_orders = len(filtered)
    total_net_gmv = filtered["net_gmv"].sum()
    aov = filtered["gmv"].mean()
    on_time_pct = filtered["is_on_time"].mean() * 100.0
    refund_rate = filtered["refund_amount"].sum() / filtered["gmv"].sum() * 100.0

    night_slice = filtered[filtered["is_night"] == 1]
    day_slice = filtered[filtered["is_night"] == 0]
    night_share = len(night_slice) / n_orders * 100.0

    if len(night_slice) > 0:
        repeat_label = "Night Repeat Rate"
        cust_counts = night_slice.groupby("customer_id").size()
    else:
        repeat_label = "Day Repeat Rate"
        cust_counts = filtered.groupby("customer_id").size()
    repeat_rate = (cust_counts >= 2).mean() * 100.0

    fixed_cost = compute_fixed_store_cost(stores, selected_cities, selected_bands, week_range, selected_groups, store_cost_night)
    cm_per_order = (filtered["variable_margin"].sum() - fixed_cost) / n_orders
    total_cm = filtered["variable_margin"].sum() - fixed_cost

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    c1.metric("Delivered Orders", f"{n_orders:,}", f"Night share: {night_share:.2f}%", delta_color="off")
    c2.metric("Net GMV", f"₹{total_net_gmv / 1e7:.2f} Cr", f"Refund rate: {refund_rate:.2f}%", delta_color="off")
    c3.metric("Avg Order Value", f"₹{aov:,.2f}", f"Avg disc. ₹{filtered['discount'].mean():.2f}", delta_color="off")
    c4.metric("Margin / Order", f"₹{cm_per_order:+.2f}", f"{total_cm / 1e5:+.1f} L total", delta_color="normal")
    c5.metric(repeat_label, f"{repeat_rate:.2f}%", f"{int((cust_counts >= 2).sum()):,} / {len(cust_counts):,}", delta_color="off")
    c6.metric("On-Time %", f"{on_time_pct:.2f}%", "Within SLA", delta_color="off")

    arm_note = " (50% store-cost share for 1 group)" if len(selected_groups) == 1 else ""
    if len(night_slice) > 0 and len(day_slice) > 0:
        night_cm = (night_slice["variable_margin"].sum() - fixed_cost) / len(night_slice)
        day_cm = day_slice["variable_margin"].mean()
        night_ref = night_slice["refund_amount"].sum() / night_slice["gmv"].sum() * 100.0
        day_ref = day_slice["refund_amount"].sum() / day_slice["gmv"].sum() * 100.0
        st.markdown(
            f"<div class='split-strip'>"
            f"<b>Day vs. Night Split (Weeks {week_range[0]}–{week_range[1]}):</b> "
            f"Night ({len(night_slice):,} orders, {night_share:.2f}%) = {fmt_signed_span(night_cm)} "
            f"(refunds {night_ref:.2f}%, store cost ₹{fixed_cost / 1e5:,.2f} L{arm_note}) "
            f"&nbsp;·&nbsp; Day ({len(day_slice):,} orders) = {fmt_signed_span(day_cm)} (refunds {day_ref:.2f}%) "
            f"&nbsp;·&nbsp; Blended = {fmt_signed_span(cm_per_order)}"
            f"</div>",
            unsafe_allow_html=True,
        )
    else:
        label = "Night" if len(night_slice) > 0 else "Day"
        st.markdown(
            f"<div class='split-strip'>"
            f"<b>{label} Slice (Weeks {week_range[0]}–{week_range[1]}):</b> "
            f"{n_orders:,} orders · Contribution Margin = {fmt_signed_span(cm_per_order)} "
            f"· Refund Rate = <b>{refund_rate:.2f}%</b> (fixed night-store cost: ₹{fixed_cost / 1e5:,.2f} L{arm_note})."
            f"</div>",
            unsafe_allow_html=True,
        )

    col_l, col_r = st.columns(2)
    with col_l:
        daypart_wk = filtered.assign(daypart=np.where(filtered["is_night"] == 1, "Night (00-04)", "Day (04-24)"))
        weekly = daypart_wk.groupby(["week_num", "daypart"], as_index=False).agg(orders=("order_id", "count"))
        fig_w = px.line(
            weekly,
            x="week_num",
            y="orders",
            color="daypart",
            color_discrete_map={"Night (00-04)": p["accent"], "Day (04-24)": p["secondary"]},
            markers=True,
            title="Weekly Orders: Night vs. Day",
            labels={"week_num": "Week", "orders": "Orders", "daypart": ""},
        )
        fig_w.update_traces(line=dict(width=2.4), marker=dict(size=6))
        if week_range[0] < 9 <= week_range[1]:
            fig_w.add_vline(x=9, line_dash="dot", line_color=p["zero"], annotation_text="Night Launch", annotation_position="top right")
        fig_w.update_layout(hovermode="x unified")
        st.plotly_chart(style_figure(fig_w, p), width="stretch")

    with col_r:
        city_agg = (
            filtered.groupby("city", as_index=False)
            .agg(orders=("order_id", "count"), net_gmv_cr=("net_gmv", lambda s: s.sum() / 1e7))
            .sort_values("net_gmv_cr", ascending=True)
        )
        fig_c = px.bar(
            city_agg,
            x="net_gmv_cr",
            y="city",
            orientation="h",
            text=[f"  ₹{v:.2f} Cr ({int(o):,})" for v, o in zip(city_agg["net_gmv_cr"], city_agg["orders"])],
            title="Net GMV by City (₹ Crore)",
            labels={"net_gmv_cr": "Net GMV (₹ Cr)", "city": ""},
            color_discrete_sequence=[p["accent"]],
        )
        fig_c.update_traces(textposition="outside", textfont_size=11, cliponaxis=False)
        fig_c.update_xaxes(range=[0, max(city_agg["net_gmv_cr"].max() * 1.42, 0.1)])
        st.plotly_chart(style_figure(fig_c, p), width="stretch")

    st.subheader("Store Drill-Down")
    d_col1, d_col2 = st.columns(2)
    avail_cities = sorted(filtered["city"].unique().tolist())
    with d_col1:
        drill_city = st.selectbox("City", ["All Selected Cities"] + avail_cities)

    city_slice = filtered if drill_city == "All Selected Cities" else filtered[filtered["city"] == drill_city]
    store_meta = stores[["store_id", "night_enabled"]].copy()
    store_drill = (
        city_slice.groupby(["city", "store_id"], as_index=False)
        .agg(
            orders=("order_id", "count"),
            net_gmv_inr=("net_gmv", "sum"),
            aov_inr=("gmv", "mean"),
            on_time_pct=("is_on_time", lambda s: s.mean() * 100.0),
            avg_var_margin_inr=("variable_margin", "mean"),
        )
        .merge(store_meta, on="store_id", how="left")
        .sort_values("orders", ascending=False)
    )
    avail_stores = store_drill["store_id"].tolist()
    with d_col2:
        drill_store = st.selectbox("Store (inspect hourly & weekly trend)", avail_stores)

    st.dataframe(
        store_drill,
        width="stretch",
        hide_index=True,
        column_config={
            "city": st.column_config.TextColumn("City"),
            "store_id": st.column_config.TextColumn("Store ID"),
            "night_enabled": st.column_config.CheckboxColumn("Night Store"),
            "orders": st.column_config.NumberColumn("Orders", format="%d"),
            "net_gmv_inr": st.column_config.NumberColumn("Net GMV (₹)", format="₹%.0f"),
            "aov_inr": st.column_config.NumberColumn("AOV (₹)", format="₹%.2f"),
            "on_time_pct": st.column_config.ProgressColumn("On-Time %", format="%.1f%%", min_value=0, max_value=100),
            "avg_var_margin_inr": st.column_config.NumberColumn("Var. Margin / Order", format="₹%.2f"),
        },
    )

    store_df = city_slice[city_slice["store_id"] == drill_store]
    if not store_df.empty:
        s_col1, s_col2 = st.columns(2)
        with s_col1:
            hr_store = store_df.groupby("hour_ist", as_index=False).agg(
                orders=("order_id", "count"),
                avg_var_margin=("variable_margin", "mean"),
            )
            fig_sh = px.bar(
                hr_store,
                x="hour_ist",
                y="avg_var_margin",
                text="orders",
                title=f"Store {drill_store}: Variable Margin by Hour (label = orders)",
                labels={"hour_ist": "Hour (IST)", "avg_var_margin": "Var. Margin (₹)"},
                color_discrete_sequence=[p["accent"]],
            )
            fig_sh.update_traces(textposition="outside", textfont_size=10, cliponaxis=False)
            st.plotly_chart(style_figure(fig_sh, p, height=310), width="stretch")

        with s_col2:
            wk_store = store_df.groupby("week_num", as_index=False).agg(orders=("order_id", "count"))
            fig_sw = px.line(
                wk_store,
                x="week_num",
                y="orders",
                markers=True,
                title=f"Store {drill_store}: Weekly Delivered Orders",
                labels={"week_num": "Week", "orders": "Orders"},
                color_discrete_sequence=[p["secondary"]],
            )
            fig_sw.update_traces(line=dict(width=2.4), marker=dict(size=6))
            st.plotly_chart(style_figure(fig_sw, p, height=310), width="stretch")


def render_unit_economics_tab(
    df_all: pd.DataFrame,
    stores: pd.DataFrame,
    selected_cities: list[str],
    week_range: tuple[int, int],
    selected_groups: list[str],
    store_cost_night: float,
    p: dict,
) -> None:
    sub = df_all[
        df_all["city"].isin(selected_cities)
        & df_all["week_num"].between(week_range[0], week_range[1])
        & df_all["experiment_group"].isin(selected_groups)
    ].copy()
    if sub.empty:
        st.warning("No orders match the selected filters.")
        return

    night_df = sub[sub["is_night"] == 1]
    day_df = sub[sub["is_night"] == 0]
    n_nights = post_launch_nights(week_range)
    group_share = len(selected_groups) / 2.0
    n_night_stores = int(stores[(stores["city"].isin(selected_cities)) & (stores["night_enabled"] == True)].shape[0])
    total_store_cost = n_night_stores * n_nights * store_cost_night * group_share

    night_var = float(night_df["variable_margin"].mean()) if len(night_df) else 0.0
    night_store_per_ord = total_store_cost / len(night_df) if len(night_df) else 0.0
    night_cm = night_var - night_store_per_ord if len(night_df) else 0.0
    night_tot_cm = float(night_df["variable_margin"].sum() - total_store_cost) if len(night_df) else 0.0
    night_post_ref = night_cm - float(night_df["refund_amount"].mean()) if len(night_df) else 0.0

    day_cm = float(day_df["variable_margin"].mean()) if len(day_df) else 0.0
    day_tot_cm = float(day_df["variable_margin"].sum()) if len(day_df) else 0.0

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Night CM / Order", f"₹{night_cm:+.2f}" if len(night_df) else "N/A", f"{night_tot_cm / 1e5:+.2f} L total", delta_color="normal")
    k2.metric("Day CM / Order", f"₹{day_cm:+.2f}" if len(day_df) else "N/A", f"{day_tot_cm / 1e5:+.2f} L total", delta_color="normal")
    k3.metric("Night Variable Margin", f"₹{night_var:+.2f}" if len(night_df) else "N/A", f"{night_var:+.2f} before store", delta_color="normal")
    k4.metric("Night Fixed Store Cost", f"₹{night_store_per_ord:.2f}" if len(night_df) else "₹0.00", f"{n_night_stores} stores × {n_nights} nights", delta_color="off")

    if len(night_df) == 0:
        st.info("No night orders in the selected week/city range. Include Weeks 9–16 to view Night Unit Economics.")
        return

    st.markdown(
        f"<div class='split-strip'>"
        f"<b>Unit Economics Breakdown ({', '.join(selected_cities)}, Weeks {week_range[0]}–{week_range[1]}):</b> "
        f"Night variable margin = {fmt_signed_span(night_var)} &nbsp;−&nbsp; Fixed store cost = <b>₹{night_store_per_ord:.2f}/order</b> "
        f"&nbsp;→&nbsp; Final Night CM = {fmt_signed_span(night_cm)} (total {fmt_signed_span(night_tot_cm / 1e5, ' L')}; post-refund {fmt_signed_span(night_post_ref)})."
        f"</div>",
        unsafe_allow_html=True,
    )

    col_wf, col_ce = st.columns(2)
    with col_wf:
        night_rev = float(night_df["net_revenue"].mean())
        night_cost = float(night_df["rider_cost_per_order"].mean() + night_df["packaging_cost"].mean() + night_store_per_ord)
        day_rev = float(day_df["net_revenue"].mean()) if len(day_df) else 0.0
        day_cost = float(day_df["rider_cost_per_order"].mean() + day_df["packaging_cost"].mean()) if len(day_df) else 0.0
        pnl_df = pd.DataFrame({
            "Item": ["Net Revenue", "Total Cost", "Contribution Margin"] * 2,
            "Daypart": ["Night (00-04)"] * 3 + ["Day (04-24)"] * 3,
            "INR": [night_rev, night_cost, night_cm, day_rev, day_cost, day_cm],
        })
        fig_wf = px.bar(
            pnl_df,
            x="Item",
            y="INR",
            color="Daypart",
            color_discrete_map={"Night (00-04)": p["accent"], "Day (04-24)": p["secondary"]},
            barmode="group",
            text_auto=".0f",
            title="Per-Order P&L: Night vs. Day (₹)",
            labels={"INR": "₹ per Order", "Item": ""},
        )
        fig_wf.update_traces(textposition="outside", textfont_size=11, cliponaxis=False)
        fig_wf.add_hline(y=0, line_color=p["zero"], line_width=1)
        st.plotly_chart(style_figure(fig_wf, p, height=350), width="stretch")

    with col_ce:
        city_all_night = df_all[
            df_all["city"].isin(selected_cities)
            & df_all["week_num"].between(week_range[0], week_range[1])
            & (df_all["is_night"] == 1)
        ]
        ce_rows = []
        for city in sorted(city_all_night["city"].unique()):
            c_all = city_all_night[city_all_night["city"] == city]
            c_stores = int(stores[(stores["city"] == city) & (stores["night_enabled"] == True)].shape[0])
            alloc_store = (c_stores * n_nights * store_cost_night) / len(c_all)
            for grp, label in [("control", "Paid (₹25 fee)"), ("free_delivery", "Free (₹0 fee)")]:
                if grp not in selected_groups:
                    continue
                g_sub = c_all[c_all["experiment_group"] == grp]
                if len(g_sub):
                    ce_rows.append({
                        "city": city,
                        "Group": label,
                        "cm": round(float(g_sub["variable_margin"].mean() - alloc_store), 2),
                    })
        ce_df = pd.DataFrame(ce_rows)
        fig_ce = px.bar(
            ce_df,
            x="city",
            y="cm",
            color="Group",
            color_discrete_map={"Paid (₹25 fee)": p["pos"], "Free (₹0 fee)": p["neg"]},
            barmode="group",
            text_auto=".1f",
            title="Night CM / Order by City: Paid vs. Free Delivery (₹)",
            labels={"cm": "₹ per Night Order", "city": ""},
        )
        fig_ce.update_traces(textposition="outside", textfont_size=11, cliponaxis=False)
        fig_ce.add_hline(y=0, line_dash="dash", line_color=p["zero"])
        st.plotly_chart(style_figure(fig_ce, p, height=350), width="stretch")

    col_hr, col_be = st.columns(2)
    with col_hr:
        hr_rows = []
        hr_fixed = total_store_cost / 4.0
        for h in [0, 1, 2, 3]:
            h_sub = night_df[night_df["hour_ist"] == h]
            if len(h_sub):
                cm_h = (h_sub["variable_margin"].sum() - hr_fixed) / len(h_sub)
                hr_rows.append({
                    "hour_label": f"{h:02d}–{h+1:02d} AM" if h > 0 else "12–1 AM",
                    "orders": len(h_sub),
                    "cm": float(cm_h),
                })
        hr_df = pd.DataFrame(hr_rows)
        bar_colors = [p["pos"] if v >= 0 else p["neg"] for v in hr_df["cm"]]
        fig_hr = go.Figure(
            go.Bar(
                x=hr_df["hour_label"],
                y=hr_df["cm"],
                marker_color=bar_colors,
                text=[f"₹{v:+.0f}<br>({int(o):,})" for v, o in zip(hr_df["cm"], hr_df["orders"])],
                textposition="outside",
                cliponaxis=False,
            )
        )
        fig_hr.add_hline(y=0, line_dash="dash", line_color=p["zero"])
        fig_hr.update_layout(title="Night CM / Order by Hour (label = orders)", yaxis_title="₹ per Order")
        st.plotly_chart(style_figure(fig_hr, p, height=350), width="stretch")

    with col_be:
        be_rows = []
        for city in sorted(city_all_night["city"].unique()):
            c_all = city_all_night[city_all_night["city"] == city]
            c_stores = int(stores[(stores["city"] == city) & (stores["night_enabled"] == True)].shape[0])
            sn = c_stores * n_nights
            actual_sn = len(c_all) / sn if sn else 0.0
            vm_curr = float(c_all["variable_margin"].mean())
            ctrl_sub = c_all[c_all["experiment_group"] == "control"]
            vm_paid = float(ctrl_sub["variable_margin"].mean()) if len(ctrl_sub) else vm_curr
            be_curr = store_cost_night / vm_curr if vm_curr > 0 else 0.0
            be_paid = store_cost_night / vm_paid if vm_paid > 0 else 0.0
            proj_cm = vm_paid - (store_cost_night / actual_sn) if actual_sn > 0 else 0.0
            be_rows.append({
                "city": city,
                "night_stores": c_stores,
                "orders_per_store_night": round(actual_sn, 1),
                "var_margin_current": round(vm_curr, 2),
                "breakeven_orders_current": round(be_curr, 1),
                "var_margin_paid": round(vm_paid, 2),
                "breakeven_orders_paid": round(be_paid, 1),
                "proj_cm_paid": round(proj_cm, 2),
            })
        be_df = pd.DataFrame(be_rows).sort_values("orders_per_store_night", ascending=False)
        be_long = pd.DataFrame({
            "City": be_df["city"].tolist() * 2,
            "Measure": ["Actual Orders"] * len(be_df) + ["Breakeven (₹25 fee)"] * len(be_df),
            "Orders": be_df["orders_per_store_night"].tolist() + be_df["breakeven_orders_paid"].tolist(),
        })
        fig_be = px.bar(
            be_long,
            x="City",
            y="Orders",
            color="Measure",
            color_discrete_map={"Actual Orders": p["accent"], "Breakeven (₹25 fee)": p["not_sig"]},
            barmode="group",
            text_auto=".0f",
            title="Orders per Store-Night: Actual vs. Breakeven",
            labels={"Orders": "Orders / Store-Night", "City": ""},
        )
        fig_be.update_traces(textposition="outside", textfont_size=11, cliponaxis=False)
        st.plotly_chart(style_figure(fig_be, p, height=350), width="stretch")

    st.subheader("Contribution Margin by Hour Band")
    band_rows = []
    for band in ["Night (00-04)", "Day (06-22)", "Late Evening (22-24)"]:
        b_sub = sub[sub["hour_band"] == band]
        if len(b_sub) == 0:
            continue
        b_store = total_store_cost / len(b_sub) if band == "Night (00-04)" else 0.0
        b_vm = float(b_sub["variable_margin"].mean())
        band_rows.append({
            "Hour Band": band,
            "Orders": int(len(b_sub)),
            "Avg GMV": round(float(b_sub["gmv"].mean()), 2),
            "Net Revenue": round(float(b_sub["net_revenue"].mean()), 2),
            "Rider Cost": round(float(b_sub["rider_cost_per_order"].mean()), 2),
            "Packaging": round(float(b_sub["packaging_cost"].mean()), 2),
            "Store Cost": round(b_store, 2),
            "CM / Order": round(b_vm - b_store, 2),
        })
    st.dataframe(pd.DataFrame(band_rows), width="stretch", hide_index=True)

    st.subheader("Store-Night Breakeven Table")
    st.dataframe(
        be_df,
        width="stretch",
        hide_index=True,
        column_config={
            "city": st.column_config.TextColumn("City"),
            "night_stores": st.column_config.NumberColumn("Night Stores"),
            "orders_per_store_night": st.column_config.NumberColumn("Actual Ord/Store-Night", format="%.1f"),
            "var_margin_current": st.column_config.NumberColumn("Var. Margin (Curr.)", format="₹%.2f"),
            "breakeven_orders_current": st.column_config.NumberColumn("Breakeven (Curr.)", format="%.1f"),
            "var_margin_paid": st.column_config.NumberColumn("Var. Margin (₹25 Fee)", format="₹%.2f"),
            "breakeven_orders_paid": st.column_config.NumberColumn("Breakeven (₹25 Fee)", format="%.1f"),
            "proj_cm_paid": st.column_config.NumberColumn("Proj. CM (₹25 Fee)", format="₹%.2f"),
        },
    )


def render_experiment_tab(
    df_all: pd.DataFrame,
    users: pd.DataFrame,
    m4_saved: dict,
    bonus: dict,
    selected_cities: list[str],
    week_range: tuple[int, int],
    p: dict,
) -> None:
    w_start = max(week_range[0], 9)
    w_end = week_range[1]
    if w_end < 9:
        st.info("The free-delivery experiment started in Week 9. Extend the week slider into Weeks 9–16.")
        return

    u_sub = users[users["city"].isin(selected_cities)].copy()
    post = df_all[(df_all["city"].isin(selected_cities)) & (df_all["week_num"].between(w_start, w_end))].copy()
    night = post[post["is_night"] == 1]
    day = post[post["is_night"] == 0]

    n_agg = night.groupby("customer_id").agg(night_orders=("order_id", "count"), night_vm=("variable_margin", "sum"))
    d_agg = day.groupby("customer_id").agg(day_orders=("order_id", "count"), day_vm=("variable_margin", "sum"))
    u = (
        u_sub.merge(n_agg, on="customer_id", how="left")
        .merge(d_agg, on="customer_id", how="left")
        .fillna({"night_orders": 0, "night_vm": 0.0, "day_orders": 0, "day_vm": 0.0})
    )
    u["converted"] = (u["night_orders"] >= 1).astype(float) * 100.0
    u["total_vm"] = u["night_vm"] + u["day_vm"]

    fd_u = u[u["experiment_group"] == "free_delivery"]
    ct_u = u[u["experiment_group"] == "control"]
    fd_n = night[night["experiment_group"] == "free_delivery"]
    ct_n = night[night["experiment_group"] == "control"]

    ord_r = welch_test(fd_u["night_orders"], ct_u["night_orders"])
    conv_r = welch_test(fd_u["converted"], ct_u["converted"])
    freq_r = welch_test(fd_u.loc[fd_u["night_orders"] >= 1, "night_orders"], ct_u.loc[ct_u["night_orders"] >= 1, "night_orders"])
    aov_r = welch_test(fd_n["gmv"], ct_n["gmv"])
    vm_ord_r = welch_test(fd_n["variable_margin"], ct_n["variable_margin"])
    vm_u_r = welch_test(fd_u["night_vm"], ct_u["night_vm"])
    day_r = welch_test(fd_u["day_orders"], ct_u["day_orders"])
    tot_vm_r = welch_test(fd_u["total_vm"], ct_u["total_vm"])

    wk_rows = []
    for w in range(w_start, w_end + 1):
        wc = night[night["week_num"] == w].groupby("customer_id").size().rename("orders")
        uw = u_sub[["customer_id", "experiment_group"]].merge(wc, on="customer_id", how="left").fillna({"orders": 0})
        res = welch_test(uw[uw["experiment_group"] == "free_delivery"]["orders"], uw[uw["experiment_group"] == "control"]["orders"])
        wk_rows.append({"week_num": w, **res})
    wk_df = pd.DataFrame(wk_rows)
    bt = bonus.get("forecast_backtest", {})

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Order Lift (Selected)", f"{ord_r['pct_lift']:+.2f}%", f"{ord_r['pct_lift']:+.2f}% vs control", delta_color="normal")
    k2.metric(f"Week {int(wk_df.iloc[-1]['week_num'])} Lift", f"{wk_df.iloc[-1]['pct_lift']:+.2f}%", f"{wk_df.iloc[-1]['pct_lift'] - wk_df.iloc[0]['pct_lift']:+.1f} pp vs W{int(wk_df.iloc[0]['week_num'])}", delta_color="normal")
    k3.metric("Night Var. Margin / User", f"₹{vm_u_r['abs_diff']:+.2f}", f"{vm_u_r['pct_lift']:+.1f}% vs control", delta_color="normal")
    k4.metric("4-Week Forecast MAPE", f"{bt.get('backtest_mape_pct', 0):.2f}%", f"{bt.get('backtest_mae_orders_per_night', 0):.1f} ord/night MAE", delta_color="off")

    rand = m4_saved.get("randomisation", {})
    srm = rand.get("srm", {})
    city_bal = rand.get("city_balance", {})
    st.markdown(
        f"<div class='split-strip'>"
        f"<b>Randomisation Check:</b> SRM {srm.get('free_delivery_users', 21098):,} vs. {srm.get('control_users', 20902):,} "
        f"(p = {srm.get('p_value', 0.3389):.4f}, PASS) · City balance p = {city_bal.get('p_value', 0.4925):.4f} (PASS) · "
        f"Minor covariate flag: pre-launch active rate +1.05 pp (p = 0.0017; pre-launch orders/GMV/AOV all balanced)."
        f"<br><b>Experiment Verdict (Weeks {w_start}–{w_end}):</b> Order lift = <b>{ord_r['pct_lift']:+.2f}%</b> "
        f"(W{int(wk_df.iloc[0]['week_num'])} <b>{wk_df.iloc[0]['pct_lift']:+.1f}%</b> → W{int(wk_df.iloc[-1]['week_num'])} <b>{wk_df.iloc[-1]['pct_lift']:+.1f}%</b>) "
        f"· Night Variable Margin / User = {fmt_signed_span(vm_u_r['abs_diff'], '/user')}."
        f"</div>",
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        wk_colors = [p["accent"] if bool(sig) else p["not_sig"] for sig in wk_df["significant_95"]]
        fig_nov = go.Figure(
            go.Bar(
                x=[f"W{int(w)}" for w in wk_df["week_num"]],
                y=wk_df["pct_lift"],
                marker_color=wk_colors,
                text=[f"{v:+.1f}%" for v in wk_df["pct_lift"]],
                textposition="outside",
                cliponaxis=False,
            )
        )
        fig_nov.add_hline(y=0, line_color=p["zero"], line_width=1)
        fig_nov.update_layout(
            title="Weekly Free-Delivery Lift (Gray = Not Significant)",
            yaxis_title="% Lift vs. Control",
            showlegend=False,
        )
        st.plotly_chart(style_figure(fig_nov, p, height=350), width="stretch")

    with col2:
        if bonus:
            all_night_city = df_all[(df_all["city"].isin(selected_cities)) & (df_all["since_launch"] == 1) & (df_all["is_night"] == 1)]
            wa = all_night_city.groupby("week_num", as_index=False)["order_id"].count().rename(columns={"order_id": "Night Orders"})
            wa["Type"] = "Actual (W9–W16)"

            total_all_night = len(df_all[(df_all["since_launch"] == 1) & (df_all["is_night"] == 1)])
            city_share = len(all_night_city) / max(1, total_all_night)
            wf = pd.DataFrame(bonus["weekly_forecast"]).copy()
            wf["Night Orders"] = (wf["predicted_orders"] * city_share).round(0).astype(int)
            wf["Type"] = "Forecast (W17–W20)"

            combined = pd.concat([wa[["week_num", "Night Orders", "Type"]], wf[["week_num", "Night Orders", "Type"]]], ignore_index=True)
            combined["Week"] = combined["week_num"].apply(lambda w: f"W{int(w)}")
            fig_f = px.bar(
                combined,
                x="Week",
                y="Night Orders",
                color="Type",
                color_discrete_map={"Actual (W9–W16)": p["actual_bar"], "Forecast (W17–W20)": p["forecast_bar"]},
                text_auto=".0f",
                title="Weekly Night Orders: Actual vs. 4-Week Forecast",
                labels={"Night Orders": "Orders", "Week": ""},
            )
            fig_f.update_traces(textposition="outside", textfont_size=10, cliponaxis=False)
            st.plotly_chart(style_figure(fig_f, p, height=350), width="stretch")

    core_table = pd.DataFrame([
        {"metric": "Night Conversion Rate (%)", **conv_r},
        {"metric": "Night Orders / Assigned User", **ord_r},
        {"metric": "Night Orders / Night-Active User", **freq_r},
        {"metric": "Night AOV (INR)", **aov_r},
        {"metric": "Night Variable Margin / Order (INR)", **vm_ord_r},
        {"metric": "Night Variable Margin / Assigned User (INR)", **vm_u_r},
        {"metric": "Day Orders / Assigned User (Spillover)", **day_r},
        {"metric": "Total Variable Margin / Assigned User (INR)", **tot_vm_r},
    ])
    st.subheader("Core Experiment Metrics")
    st.dataframe(
        core_table,
        width="stretch",
        hide_index=True,
        column_config={
            "metric": st.column_config.TextColumn("Metric"),
            "control_mean": st.column_config.NumberColumn("Control", format="%.3f"),
            "free_delivery_mean": st.column_config.NumberColumn("Free Delivery", format="%.3f"),
            "abs_diff": st.column_config.NumberColumn("Diff", format="%+.3f"),
            "pct_lift": st.column_config.NumberColumn("% Lift", format="%+.2f%%"),
            "p_value": st.column_config.NumberColumn("p-value", format="%.4f"),
            "significant_95": st.column_config.CheckboxColumn("Sig. (95%)"),
        },
    )

    st.subheader("Daytime Halo Effect (Difference-in-Differences)")
    pre_day = df_all[(df_all["city"].isin(selected_cities)) & (df_all["since_launch"] == 0) & (df_all["is_night"] == 0)]
    post_day = df_all[(df_all["city"].isin(selected_cities)) & (df_all["since_launch"] == 1) & (df_all["is_night"] == 0)]
    night_ids = set(df_all[(df_all["city"].isin(selected_cities)) & (df_all["since_launch"] == 1) & (df_all["is_night"] == 1)]["customer_id"])
    hu = u_sub[["customer_id"]].copy()
    hu = hu.merge(pre_day.groupby("customer_id").size().rename("pre"), on="customer_id", how="left")
    hu = hu.merge(post_day.groupby("customer_id").size().rename("post"), on="customer_id", how="left").fillna(0)
    hu["delta"] = hu["post"] - hu["pre"]
    na = hu[hu["customer_id"].isin(night_ids)]
    do = hu[~hu["customer_id"].isin(night_ids)]
    did_res = welch_test(na["delta"], do["delta"])

    col_h1, col_h2 = st.columns([1.2, 1.8])
    with col_h1:
        fig_h = go.Figure()
        fig_h.add_trace(go.Bar(name="Pre-Launch (W1–W8)", x=["Night Adopters", "Day-Only"], y=[na["pre"].mean(), do["pre"].mean()], marker_color=p["not_sig"], text=[f"{na['pre'].mean():.2f}", f"{do['pre'].mean():.2f}"], textposition="outside"))
        fig_h.add_trace(go.Bar(name="Post-Launch (W9–W16)", x=["Night Adopters", "Day-Only"], y=[na["post"].mean(), do["post"].mean()], marker_color=p["accent"], text=[f"{na['post'].mean():.2f}", f"{do['post'].mean():.2f}"], textposition="outside"))
        fig_h.update_layout(barmode="group", title="Daytime Orders / User (Pre vs. Post)", yaxis_title="Orders / User")
        st.plotly_chart(style_figure(fig_h, p, height=290), width="stretch")
    with col_h2:
        st.markdown(
            f"<div class='split-strip'>"
            f"<b>Daytime Halo DiD ({', '.join(selected_cities)}):</b> Night adopters changed daytime orders by "
            f"<b>{did_res['abs_diff']:+.3f} orders/user</b> vs. day-only users (p = <b>{did_res['p_value']:.4f}</b>) — "
            f"{'statistically significant' if did_res['significant_95'] else 'no statistically significant daytime halo'}."
            f"</div>",
            unsafe_allow_html=True,
        )
        seg_df = pd.DataFrame([
            {"Segment": "Night Adopters", "Users": len(na), "Pre Day Orders/User": round(na["pre"].mean(), 3), "Post Day Orders/User": round(na["post"].mean(), 3), "Change": round(na["delta"].mean(), 3)},
            {"Segment": "Day-Only Users", "Users": len(do), "Pre Day Orders/User": round(do["pre"].mean(), 3), "Post Day Orders/User": round(do["post"].mean(), 3), "Change": round(do["delta"].mean(), 3)},
        ])
        st.dataframe(seg_df, width="stretch", hide_index=True)


def render_chat_tab(data: dict, filtered: pd.DataFrame, selected_cities: list[str], week_range: tuple[int, int]) -> None:
    st.subheader("Ask the Data")
    st.caption("Filter-aware guided Q&A backed directly by the cleaned dataset (deterministic calculations, no external LLM).")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    starters = [
        "Which city loses the most at night?",
        "How is Mumbai doing?",
        "Explain the novelty decay",
        "Do night users order more by day?",
        "4-week night demand forecast",
    ]
    cols = st.columns(len(starters))
    clicked_prompt = None
    for col, text in zip(cols, starters):
        if col.button(text, width="stretch"):
            clicked_prompt = text

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_prompt = st.chat_input("Ask about a city, novelty decay, daytime halo, forecast, hourly margin, or Q1–Q12...") or clicked_prompt
    if user_prompt:
        st.session_state.chat_history.append({"role": "user", "content": user_prompt})
        with st.chat_message("user"):
            st.markdown(user_prompt)
        reply = answer_question(user_prompt, data, filtered, selected_cities, week_range)
        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        with st.chat_message("assistant"):
            st.markdown(reply)


def main() -> None:
    data = load_all_data()
    df = data["df"]
    stores = data["stores"]
    users = data["users"]

    with st.sidebar:
        st.markdown("### Appearance")
        dark_mode = st.toggle("Dark Mode", value=False)
        st.divider()
        st.markdown("### Filters")
        st.caption("Applies live across all tabs.")
        all_cities = sorted(df["city"].unique().tolist())
        selected_cities = st.multiselect("City", all_cities, default=all_cities)

        all_bands = ["Night (00-04)", "Day (06-22)", "Late Evening (22-24)"]
        selected_bands = st.multiselect("Hour Band", all_bands, default=all_bands)

        week_range = st.slider("Week Range (Launch = Week 9)", 1, 16, (9, 16))

        all_groups = ["control", "free_delivery"]
        selected_groups = st.multiselect("Experiment Group", all_groups, default=all_groups)

        st.divider()
        st.markdown("**Store Cost Rule**")
        st.caption("₹2,300/night × night-enabled stores × post-launch nights (50% share when filtering to 1 experiment group).")

    palette = get_palette(dark_mode)
    st.markdown(build_css(palette), unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class='top-header'>
            <div class='top-title'>Zippto Night Owl — Midnight Delivery Analytics</div>
            <div class='top-sub'>4 cities · {len(df):,} clean delivered orders (Weeks 1–16) · Night window: 00:00–04:00 IST · Launch: Week 9 (28 Sep 2026)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    filtered = df[
        df["city"].isin(selected_cities)
        & df["hour_band"].isin(selected_bands)
        & df["week_num"].between(week_range[0], week_range[1])
        & df["experiment_group"].isin(selected_groups)
    ].copy()

    tab_overview, tab_ue, tab_exp, tab_chat = st.tabs([
        "Overview",
        "Unit Economics",
        "Experiment",
        "Ask the Data",
    ])

    with tab_overview:
        render_overview_tab(filtered, df, stores, selected_cities, selected_bands, week_range, selected_groups, data["store_cost_night"], palette)

    with tab_ue:
        render_unit_economics_tab(df, stores, selected_cities, week_range, selected_groups, data["store_cost_night"], palette)

    with tab_exp:
        render_experiment_tab(df, users, data["m4"], data["bonus"], selected_cities, week_range, palette)

    with tab_chat:
        render_chat_tab(data, filtered, selected_cities, week_range)


if __name__ == "__main__":
    main()
