# M2 — Unit Economics & Contribution Margin Analysis

## Executive Answer: Are Night Orders Margin-Positive?

**No — on a blended basis, night orders lose ₹21.52 per order** (total 8-week contribution loss of **₹631,513.43** across 29,343 night orders), compared to **+₹97.17 per order** during the day.

However, the loss is **not uniform**:
- **Variable margin before fixed store costs is positive (+₹48.71/order)** across all 4 cities.
- **Fixed night store overhead (₹2,300/store-night × 16 stores × 56 nights = ₹20.61L)** adds **₹70.23/order** on average, flipping every city negative.
- **Two-tier city split:** Bengaluru (**₹-1.77**) and Mumbai (**₹-9.41**) are near breakeven, whereas Gurugram (**₹-50.65**) and Hyderabad (**₹-52.14**) bleed heavily due to low order density (~23 orders/store-night vs. ~40–45 in Bengaluru/Mumbai).
- **Delivery fee lever:** Among paying `control` users (₹25 fee), **Bengaluru (+₹10.67) and Mumbai (+₹4.52) are already contribution-margin positive** at night, while `free_delivery` (₹0 fee) pushes all four cities deeply negative.
- **Hour-of-night cliff:** Midnight–1 AM (`hour 0`) is **+₹6.90/order** (42% of night volume), whereas 3 AM–4 AM (`hour 3`) loses **₹124.64/order** (**₹369,294**, over half of total night losses).

---

## 1. Per-Order Margin Waterfall: Night vs. Day

![Night vs Day Waterfall](figures/m2_margin_waterfall.png)

| daypart | orders | avg_gmv | avg_discount | avg_goods_margin | avg_delivery_fee | avg_net_revenue | avg_rider_cost | avg_packaging_cost | avg_variable_margin | avg_store_cost | contribution_margin_per_order | total_contribution_inr |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Night (00-04) | 29,343 | 475.08 | 10.84 | 102.13 | 11.58 | 113.71 | 58.00 | 7.00 | 48.71 | 70.23 | -21.52 | -631,513.43 |
| Day (04-24) | 144,383 | 575.30 | 11.73 | 123.99 | 15.00 | 138.99 | 34.81 | 7.00 | 97.17 | 0.00 | 97.17 | 14,030,313.76 |

---

## 2. Contribution Margin by Hour Band

![Hour Band and Weekly Trend](figures/m2_hour_band_and_weekly_trend.png)

| hour_band | orders | avg_gmv | avg_discount | avg_goods_margin | avg_delivery_fee | avg_net_revenue | avg_rider_cost | avg_packaging_cost | avg_variable_margin | avg_store_cost | contribution_margin_per_order | total_contribution_inr |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Night (00-04) | 29,343 | 475.08 | 10.84 | 102.13 | 11.58 | 113.71 | 58.00 | 7.00 | 48.71 | 70.23 | -21.52 | -631,513.43 |
| Day (06-22) | 129,727 | 575.28 | 11.73 | 123.98 | 15.00 | 138.98 | 34.00 | 7.00 | 97.98 | 0.00 | 97.98 | 12,710,941.25 |
| Late Evening (22-24) | 14,656 | 575.48 | 11.74 | 124.02 | 15.00 | 139.02 | 42.00 | 7.00 | 90.02 | 0.00 | 90.02 | 1,319,372.51 |

### Night Window Hourly Breakdown (00:00–04:00 IST)

| hour_ist | orders | avg_gmv | avg_discount | avg_goods_margin | avg_delivery_fee | avg_net_revenue | avg_rider_cost | avg_packaging_cost | avg_variable_margin | avg_store_cost | contribution_margin_per_order | total_contribution_inr |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 12,281 | 475.64 | 10.69 | 102.29 | 11.56 | 113.85 | 58.00 | 7.00 | 48.85 | 41.95 | 6.90 | 84,757.61 |
| 1 | 8,796 | 473.46 | 10.93 | 101.76 | 11.44 | 113.20 | 58.00 | 7.00 | 48.20 | 58.57 | -10.38 | -91,267.07 |
| 2 | 5,303 | 475.11 | 11.02 | 102.10 | 11.83 | 113.93 | 58.00 | 7.00 | 48.93 | 97.15 | -48.22 | -255,709.59 |
| 3 | 2,963 | 477.45 | 10.86 | 102.65 | 11.59 | 114.24 | 58.00 | 7.00 | 49.24 | 173.88 | -124.64 | -369,294.38 |

---

## 3. Night vs. Day Unit Economics by City

![City Night Margin](figures/m2_city_night_margin.png)

### Night Orders by City

| city | orders | avg_gmv | avg_discount | avg_goods_margin | avg_delivery_fee | avg_net_revenue | avg_rider_cost | avg_packaging_cost | avg_variable_margin | avg_store_cost | contribution_margin_per_order | total_contribution_inr |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hyderabad | 5,061 | 478.21 | 11.08 | 102.77 | 11.89 | 114.65 | 58.00 | 7.00 | 49.65 | 101.80 | -52.14 | -263,896.17 |
| Gurugram | 5,239 | 471.39 | 10.92 | 101.30 | 11.38 | 112.68 | 58.00 | 7.00 | 47.68 | 98.34 | -50.65 | -265,379.95 |
| Mumbai | 8,973 | 472.94 | 10.77 | 101.68 | 11.33 | 113.01 | 58.00 | 7.00 | 48.01 | 57.42 | -9.41 | -84,421.58 |
| Bengaluru | 10,070 | 477.32 | 10.74 | 102.65 | 11.75 | 114.39 | 58.00 | 7.00 | 49.39 | 51.16 | -1.77 | -17,815.72 |

### Day Orders by City

| city | orders | avg_gmv | avg_discount | avg_goods_margin | avg_delivery_fee | avg_net_revenue | avg_rider_cost | avg_packaging_cost | avg_variable_margin | avg_store_cost | contribution_margin_per_order | total_contribution_inr |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gurugram | 25,770 | 577.50 | 11.88 | 124.44 | 15.00 | 139.44 | 34.81 | 7.00 | 97.63 | 0.00 | 97.63 | 2,515,802.12 |
| Hyderabad | 25,581 | 575.15 | 11.80 | 123.94 | 15.00 | 138.94 | 34.80 | 7.00 | 97.14 | 0.00 | 97.14 | 2,484,849.01 |
| Mumbai | 44,353 | 575.08 | 11.62 | 123.96 | 15.00 | 138.96 | 34.82 | 7.00 | 97.14 | 0.00 | 97.14 | 4,308,567.26 |
| Bengaluru | 48,679 | 574.42 | 11.70 | 123.80 | 15.00 | 138.80 | 34.81 | 7.00 | 96.98 | 0.00 | 96.98 | 4,721,095.36 |

---

## 4. Night Contribution Margin by City & Experiment Group

| city | experiment_group | orders | avg_gmv | avg_delivery_fee | avg_variable_margin | allocated_store_cost | contribution_margin_per_order |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Bengaluru | control | 4,731 | 473.65 | 25.00 | 61.83 | 51.16 | 10.67 |
| Bengaluru | free_delivery | 5,339 | 480.58 | 0.00 | 38.37 | 51.16 | -12.79 |
| Gurugram | control | 2,385 | 470.52 | 25.00 | 61.08 | 98.34 | -37.26 |
| Gurugram | free_delivery | 2,854 | 472.12 | 0.00 | 36.49 | 98.34 | -61.85 |
| Hyderabad | control | 2,406 | 480.80 | 25.00 | 63.28 | 101.80 | -38.52 |
| Hyderabad | free_delivery | 2,655 | 475.86 | 0.00 | 37.31 | 101.80 | -64.49 |
| Mumbai | control | 4,067 | 474.24 | 25.00 | 61.93 | 57.42 | 4.52 |
| Mumbai | free_delivery | 4,906 | 471.86 | 0.00 | 36.47 | 57.42 | -20.95 |

---

## 5. Weekly Night Margin Trend (Weeks 9–16)

| week_num | orders | avg_gmv | avg_discount | avg_goods_margin | avg_delivery_fee | avg_net_revenue | avg_rider_cost | avg_packaging_cost | avg_variable_margin | avg_store_cost | contribution_margin_per_order | total_contribution_inr |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 9 | 3,946 | 468.94 | 10.70 | 100.81 | 10.51 | 111.32 | 58.00 | 7.00 | 46.32 | 65.28 | -18.96 | -74,807.40 |
| 10 | 3,766 | 480.76 | 10.93 | 103.36 | 10.95 | 114.31 | 58.00 | 7.00 | 49.31 | 68.40 | -19.09 | -71,907.15 |
| 11 | 3,791 | 473.86 | 11.14 | 101.80 | 11.73 | 113.53 | 58.00 | 7.00 | 48.53 | 67.95 | -19.42 | -73,619.05 |
| 12 | 3,560 | 473.79 | 10.44 | 101.94 | 11.60 | 113.54 | 58.00 | 7.00 | 48.54 | 72.36 | -23.82 | -84,807.77 |
| 13 | 3,538 | 475.65 | 10.87 | 102.25 | 11.84 | 114.09 | 58.00 | 7.00 | 49.09 | 72.81 | -23.72 | -83,929.26 |
| 14 | 3,637 | 477.81 | 10.90 | 102.72 | 11.71 | 114.42 | 58.00 | 7.00 | 49.42 | 70.83 | -21.40 | -77,843.32 |
| 15 | 3,567 | 472.87 | 10.93 | 101.63 | 11.99 | 113.62 | 58.00 | 7.00 | 48.62 | 72.22 | -23.60 | -84,179.62 |
| 16 | 3,538 | 477.31 | 10.79 | 102.64 | 12.44 | 115.08 | 58.00 | 7.00 | 50.08 | 72.81 | -22.73 | -80,419.86 |

---

## 6. Store-Night Breakeven Analysis

| city | night_stores | orders_per_store_night | var_margin_current | breakeven_orders_current | var_margin_if_fee_restored | breakeven_orders_if_fee_restored | cm_if_fee_restored_at_current_vol |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Bengaluru | 4 | 44.96 | 49.39 | 46.57 | 61.83 | 37.20 | 10.67 |
| Gurugram | 4 | 23.39 | 47.68 | 48.23 | 61.08 | 37.66 | -37.26 |
| Hyderabad | 4 | 22.59 | 49.65 | 46.32 | 63.28 | 36.35 | -38.52 |
| Mumbai | 4 | 40.06 | 48.01 | 47.91 | 61.93 | 37.14 | 4.52 |

---

## 7. Refund Sensitivity Check

Headline figures above strictly follow `cost_sheet.json` (`22% × (GMV - discount) + delivery_fee - rider - packaging - store`). Deducting full refunded GMV per order provides a conservative economic floor:

| daypart | orders | base_cm_per_order | avg_refund_per_order | cm_after_full_refund_deduction |
| --- | --- | --- | --- | --- |
| Night (00-04) | 29,343 | -21.52 | 12.92 | -34.44 |
| Day (04-24) | 144,383 | 97.17 | 10.42 | 86.76 |
