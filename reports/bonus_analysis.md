# Bonus Analysis — Daytime Halo Effect & 4-Week Night Demand Forecast

## Bonus 1: Do Night Users Order More During the Day Too?

Using a **Difference-in-Differences (DiD)** comparison across Pre-Launch (Weeks 1–8) vs. Post-Launch (Weeks 9–16) to control for baseline selection bias:
- **DiD Daytime Orders / User:** **-0.053** (95% CI: `-0.114` to `+0.008`, p = `0.0889`)
- **DiD Daytime GMV / User:** **₹-31.69** (95% CI: `₹-70.57` to `₹+7.20`, p = `0.1102`)

![Daytime Halo DiD](figures/bonus_halo_did.png)

| segment | users | pre_day_orders_per_user | post_day_orders_per_user | delta_day_orders | pre_day_gmv_per_user | post_day_gmv_per_user | delta_day_gmv |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Night Adopters (>=1 night order) | 8,968 | 3.45 | 3.44 | -0.01 | 1,991.08 | 1,976.54 | -14.53 |
| Day-Only Users (0 night orders) | 33,032 | 3.40 | 3.44 | 0.04 | 1,960.87 | 1,978.02 | 17.15 |

---

## Bonus 2: 4-Week Night Demand Forecast (Weeks 17–20)

- **Model:** Daily linear trend + day-of-week seasonality fit on the 56 post-launch nights (2026-09-28 to 2026-11-22).
- **2-Week Holdout Backtest (Weeks 15–16):** MAE = **23.60 orders/night**, MAPE = **4.61%**.
- **Daily Trend Slope:** `-1.053` orders/day (mild downward drift post-novelty).
- **Projected 4-Week Volume (Weeks 17–20):** **13,433 night orders**.

![4-Week Night Demand Forecast](figures/bonus_4w_forecast.png)

### Weekly Forecast (Weeks 17–20)

| week_num | predicted_orders | ci_low | ci_high |
| --- | --- | --- | --- |
| 17 | 3,436 | 3,086 | 3,785 |
| 18 | 3,384 | 3,034 | 3,734 |
| 19 | 3,332 | 2,983 | 3,682 |
| 20 | 3,281 | 2,931 | 3,631 |

### City-Level 4-Week Forecast

| city | historical_share_pct | forecast_4w_orders | forecast_orders_per_store_night |
| --- | --- | --- | --- |
| Bengaluru | 34.32 | 4,610 | 41.16 |
| Gurugram | 17.85 | 2,398 | 21.41 |
| Hyderabad | 17.25 | 2,317 | 20.69 |
| Mumbai | 30.58 | 4,108 | 36.68 |
