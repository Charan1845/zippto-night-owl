# M4 — Free-Delivery Experiment Readout & Novelty Analysis

## Executive Summary

- **Randomisation check (mostly clean, one minor covariate flag):** SRM passes (`21,098` free-delivery vs. `20,902` control, p = `0.3389`), city allocation is balanced (p = `0.4925`), and pre-launch Weeks 1–8 orders/user (p = `0.8257`), GMV/user (p = `0.5337`), and AOV (p = `0.1381`) are balanced. However, pre-launch active-user rate is **+1.05 pp** higher in `free_delivery` (p = `0.0017`), which we flag as a minor baseline imbalance.
- **Volume lift comes from frequency, not conversion or AOV:** Free delivery lifted night orders per assigned user by **+14.85%** (95% CI: `+10.30%` to `+19.41%`, p < 0.0001). Night conversion lift (**+1.67%**, p = `0.3773`) and AOV lift (**+0.21%**, p = `0.7072`) are **not statistically significant**; the gain came from order frequency among night buyers (**+12.97%**, p < 0.0001).
- **Strong novelty decay — lift vanishes by Week 16:** Lift peaked in Week 9 at **+36.57%** and decayed steadily to **+7.47%** in Week 15 (p = `0.0620`, not significant) and **-0.03%** in Week 16 (p = `0.9940`). Early Weeks 9–12 averaged **+22.37%** vs. Late Weeks 13–16 at **+7.46%**.
- **Economics verdict — value-destructive:** Waiving the ₹25 delivery fee cuts night variable margin per order by **₹24.73** (**-39.89%**), reduces **night variable margin per assigned user by ₹12.48** (**-30.96%**, p < 0.0001), and lowers **total (Day + Night) variable margin per assigned user by ₹7.46** (**-2.01%**, p = `0.0204`).
- **Daytime spillover:** Day orders per assigned user moved by **+0.95%** (p = `0.2752`, not significant).

---

## 1. Randomisation & Pre-Launch Balance Checks (Weeks 1–8)

- **Sample Ratio Mismatch (SRM):** `free_delivery` = 21,098 (50.23%), `control` = 20,902 → $\chi^2$ = 0.9147, p = 0.3389 (**PASS**).
- **City Distribution Balance:** $\chi^2$ = 2.4062, p = 0.4925 (**PASS**).

| metric | control_mean | free_delivery_mean | abs_diff | ci_low | ci_high | pct_lift | ci_low_pct | ci_high_pct | t_stat | p_value | significant_95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pre-Launch Active User Rate (%) | 85.77 | 86.82 | 1.0500 | 0.3900 | 1.7100 | 1.23 | 0.46 | 1.99 | 3.13 | 0.0017 | True |
| Pre-Launch Orders / Assigned User | 3.41 | 3.41 | -0.0065 | -0.0648 | 0.0517 | -0.19 | -1.90 | 1.52 | -0.2200 | 0.8257 | False |
| Pre-Launch GMV / Assigned User (INR) | 1,972.91 | 1,961.78 | -11.13 | -46.19 | 23.93 | -0.56 | -2.34 | 1.21 | -0.6220 | 0.5337 | False |
| Pre-Launch AOV (INR) | 577.87 | 575.71 | -2.16 | -5.01 | 0.6934 | -0.37 | -0.87 | 0.12 | -1.4830 | 0.1381 | False |

---

## 2. Core Experiment Metrics (Weeks 9–16, Since Launch)

![Core Experiment Metrics with 95% CI](figures/m4_core_metrics_ci.png)

| metric | control_mean | free_delivery_mean | abs_diff | ci_low | ci_high | pct_lift | ci_low_pct | ci_high_pct | t_stat | p_value | significant_95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Night Conversion Rate (%) | 21.18 | 21.53 | 0.3500 | -0.4300 | 1.1400 | 1.67 | -2.03 | 5.37 | 0.8830 | 0.3773 | False |
| Night Orders / Assigned User | 0.6501 | 0.7467 | 0.0966 | 0.0670 | 0.1262 | 14.85 | 10.30 | 19.41 | 6.39 | < 0.0001 | True |
| Night Orders / Night-Active User | 3.07 | 3.47 | 0.3982 | 0.3291 | 0.4674 | 12.97 | 10.72 | 15.22 | 11.30 | < 0.0001 | True |
| Night AOV (INR / Order) | 474.54 | 475.54 | 0.9932 | -4.19 | 6.18 | 0.21 | -0.88 | 1.30 | 0.3760 | 0.7072 | False |
| Night Variable Margin (INR / Order) | 61.99 | 37.26 | -24.73 | -25.86 | -23.59 | -39.89 | -41.72 | -38.06 | -42.67 | < 0.0001 | True |
| Night Variable Margin / Assigned User (INR) | 40.30 | 27.82 | -12.48 | -14.16 | -10.80 | -30.96 | -35.13 | -26.80 | -14.57 | < 0.0001 | True |
| Day Orders / Assigned User (Spillover) | 3.42 | 3.45 | 0.0326 | -0.0260 | 0.0912 | 0.95 | -0.76 | 2.67 | 1.0910 | 0.2752 | False |
| Total Variable Margin / Assigned User (INR) | 371.84 | 364.37 | -7.46 | -13.77 | -1.1580 | -2.01 | -3.70 | -0.31 | -2.32 | 0.0204 | True |
| Night On-Time Delivery % (Interference Check) | 80.26 | 80.36 | 0.1000 | -0.8100 | 1.0200 | 0.13 | -1.01 | 1.27 | 0.2240 | 0.8225 | False |

---

## 3. Novelty Effect Analysis (Week-by-Week, Weeks 9–16)

![Weekly Novelty Lift](figures/m4_weekly_novelty_lift.png)

### Early vs. Late Period Summary

| period | control_mean | free_delivery_mean | abs_diff | ci_low | ci_high | pct_lift | ci_low_pct | ci_high_pct | t_stat | p_value | significant_95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Early (Weeks 9-12) | 0.3224 | 0.3945 | 0.0721 | 0.0549 | 0.0893 | 22.37 | 17.03 | 27.71 | 8.21 | < 0.0001 | True |
| Late (Weeks 13-16) | 0.3277 | 0.3522 | 0.0244 | 0.0080 | 0.0409 | 7.46 | 2.44 | 12.48 | 2.91 | 0.0036 | True |

### Week-by-Week Lift in Night Orders per Assigned User

| week_num | control_mean | free_delivery_mean | abs_diff | ci_low | ci_high | pct_lift | ci_low_pct | ci_high_pct | t_stat | p_value | significant_95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 9 | 0.0794 | 0.1084 | 0.0290 | 0.0222 | 0.0358 | 36.57 | 28.02 | 45.13 | 8.38 | < 0.0001 | True |
| 10 | 0.0789 | 0.1003 | 0.0214 | 0.0149 | 0.0280 | 27.19 | 18.90 | 35.48 | 6.43 | < 0.0001 | True |
| 11 | 0.0851 | 0.0954 | 0.0103 | 0.0037 | 0.0169 | 12.05 | 4.29 | 19.80 | 3.04 | 0.0023 | True |
| 12 | 0.0790 | 0.0904 | 0.0114 | 0.0051 | 0.0177 | 14.42 | 6.47 | 22.38 | 3.56 | 0.0004 | True |
| 13 | 0.0801 | 0.0883 | 0.0082 | 0.0019 | 0.0145 | 10.19 | 2.31 | 18.07 | 2.54 | 0.0112 | True |
| 14 | 0.0815 | 0.0917 | 0.0102 | 0.0038 | 0.0166 | 12.51 | 4.68 | 20.34 | 3.13 | 0.0017 | True |
| 15 | 0.0819 | 0.0880 | 0.0061 | -0.0003 | 0.0125 | 7.47 | -0.37 | 15.31 | 1.8670 | 0.0620 | False |
| 16 | 0.0843 | 0.0842 | -0.0000 | -0.0063 | 0.0063 | -0.03 | -7.50 | 7.44 | -0.0080 | 0.9940 | False |

---

## 4. City-Level Experiment Heterogeneity

| city | control_orders_per_user | free_orders_per_user | orders_pct_lift | orders_p_value | control_var_margin_per_user | free_var_margin_per_user | var_margin_diff_inr | var_margin_p_value |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bengaluru | 0.6646 | 0.7359 | 10.74 | 0.0057 | 41.09 | 28.24 | -12.85 | < 0.0001 |
| Gurugram | 0.6280 | 0.7654 | 21.88 | 0.0001 | 38.35 | 27.93 | -10.43 | < 0.0001 |
| Hyderabad | 0.6449 | 0.7124 | 10.47 | 0.0558 | 40.81 | 26.58 | -14.23 | < 0.0001 |
| Mumbai | 0.6503 | 0.7681 | 18.12 | < 0.0001 | 40.27 | 28.01 | -12.26 | < 0.0001 |

---

## 5. Honest Uncertainty: Could the Experiment Result Be Wrong?

1. **Shared rider & store pool interference (SUTVA violation):** Both groups share the same 240 riders and 16 night stores. Extra orders from `free_delivery` can congest riders and slow down `control` deliveries, biasing the control baseline downward (on-time % difference is explicitly tracked in Section 2).
2. **Novelty decay vs. steady-state equilibrium:** The 8-week average lift (+14.85%) overstates steady-state impact because early-week curiosity inflates the pooled average; Week 13–16 lift is a much cleaner estimate of durable demand.
3. **8-week observation horizon vs. long-term LTV:** If free delivery converts users who later keep ordering *after* the ₹25 fee is reintroduced, an 8-week margin readout understates long-term value — though the steep weekly decay suggests most incremental orders are fee-sensitive rather than durable habit.
4. **Multiple testing:** We test 9 metrics across 4 cities and 8 weeks; primary decisions should anchor on the pre-specified north-star metrics (night orders/user and variable margin/user), both of which pass at p < 0.0001.
