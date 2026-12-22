# M3 — Audited Answers to the 12 Business Questions (Q1–Q12)

> **Verification:** Executed directly from `sql/03_business_questions_q1_q12.sql` (SQLite 3 + MySQL 8.0 dialect) and cross-verified 100% against independent pandas logic.
> **Definitions:** Night = `00:00–04:00 IST` (`hour_ist IN 0,1,2,3`); Since launch = `>= 2026-09-28 00:00:00 IST` (Weeks 9–16); Refunds joined to parent `order_id` so attribution inherits the parent order's timestamp and day/night window; Night store cost (`₹2,300/store/night`) spans all `16 night-enabled stores × 56 calendar nights = 896 store-nights` (`₹2,060,800` total).

## Summary Answer Table

| # | Business Question | Audited Answer |
| :--- | :--- | :--- |
| **Q1** | Clean delivered orders (all 16 weeks) | **316,981** delivered orders |
| **Q2** | Net GMV (GMV minus refunds) by city since launch, ranked | #1 Bengaluru: ₹32,123,771.74; #2 Mumbai: ₹29,164,027.49; #3 Gurugram: ₹17,017,372.66; #4 Hyderabad: ₹16,815,852.52 |
| **Q3** | Share of orders since launch that are night orders (%) | **16.89%** (29,343 / 173,726) |
| **Q4** | Average order value (GMV) of night and day orders since launch | Night: **₹475.08** · Day: **₹575.30** |
| **Q5** | On-time % (delivered within promised minutes) for night and day since launch | Night: **80.31%** · Day: **66.58%** |
| **Q6** | Contribution margin per order for night and day orders since launch | Night: **-₹21.52** · Day: **+₹97.17** |
| **Q7** | City with the most negative contribution margin per night order | **Hyderabad** (**-₹52.14**/order across 5,061 night orders) |
| **Q8** | Night repeat rate (% of night customers since launch placing 2+ night orders) | **85.72%** (7,687 / 8,968 customers) |
| **Q9** | Refund rate (refunded GMV as % of GMV) for night and day since launch | Night: **2.72%** · Day: **1.81%** |
| **Q10** | Duplicate order rows removed | **3,702** duplicate order rows |
| **Q11** | Raw rows with timestamps stamped in UTC | **102,224** raw rows |
| **Q12** | Experiment: night orders per assigned user (free-delivery vs control) & % lift | `free_delivery`: **0.7467** (15,754/21,098) · `control`: **0.6501** (13,589/20,902) · Lift: **+14.85%** |

---

## Full Queries & Output Tables

### Q1. Clean delivered orders (all 16 weeks)

**Answer:** **316,981** delivered orders

| clean_delivered_orders_16w |
| --- |
| 316,981 |

<details>
<summary>SQL Query (Q1)</summary>

```sql
SELECT COUNT(*) AS clean_delivered_orders_16w
FROM orders_delivered;
```
</details>

### Q2. Net GMV (GMV minus refunds) by city since launch, ranked

**Answer:** #1 Bengaluru: ₹32,123,771.74; #2 Mumbai: ₹29,164,027.49; #3 Gurugram: ₹17,017,372.66; #4 Hyderabad: ₹16,815,852.52

| city_rank | city | gross_gmv_inr | refunded_gmv_inr | net_gmv_inr |
| --- | --- | --- | --- | --- |
| 1 | Bengaluru | 32,768,928.70 | 645,156.96 | 32,123,771.74 |
| 2 | Mumbai | 29,750,190.00 | 586,162.51 | 29,164,027.49 |
| 3 | Gurugram | 17,351,666.92 | 334,294.26 | 17,017,372.66 |
| 4 | Hyderabad | 17,133,019.82 | 317,167.30 | 16,815,852.52 |

<details>
<summary>SQL Query (Q2)</summary>

```sql
WITH refund_by_order AS (
    SELECT parent_order_id, SUM(refund_amount) AS refund_amount
    FROM refunds
    GROUP BY parent_order_id
),
city_gmv AS (
    SELECT
        o.city,
        ROUND(SUM(o.gmv), 2) AS gross_gmv_inr,
        ROUND(SUM(COALESCE(r.refund_amount, 0)), 2) AS refunded_gmv_inr,
        ROUND(SUM(o.gmv) - SUM(COALESCE(r.refund_amount, 0)), 2) AS net_gmv_inr
    FROM orders_delivered o
    LEFT JOIN refund_by_order r ON o.order_id = r.parent_order_id
    WHERE o.since_launch = 1
    GROUP BY o.city
)
SELECT
    RANK() OVER (ORDER BY net_gmv_inr DESC) AS city_rank,
    city,
    gross_gmv_inr,
    refunded_gmv_inr,
    net_gmv_inr
FROM city_gmv
ORDER BY city_rank;
```
</details>

### Q3. Share of orders since launch that are night orders (%)

**Answer:** **16.89%** (29,343 / 173,726)

| night_orders | total_orders_since_launch | night_order_share_pct |
| --- | --- | --- |
| 29,343.00 | 173,726.00 | 16.89 |

<details>
<summary>SQL Query (Q3)</summary>

```sql
SELECT
    SUM(is_night) AS night_orders,
    COUNT(*) AS total_orders_since_launch,
    ROUND(100.0 * SUM(is_night) / COUNT(*), 2) AS night_order_share_pct
FROM orders_delivered
WHERE since_launch = 1;
```
</details>

### Q4. Average order value (GMV) of night and day orders since launch

**Answer:** Night: **₹475.08** · Day: **₹575.30**

| daypart | orders | aov_inr |
| --- | --- | --- |
| Night (00:00-04:00 IST) | 29,343 | 475.08 |
| Day (04:00-24:00 IST) | 144,383 | 575.30 |

<details>
<summary>SQL Query (Q4)</summary>

```sql
SELECT
    CASE WHEN is_night = 1 THEN 'Night (00:00-04:00 IST)' ELSE 'Day (04:00-24:00 IST)' END AS daypart,
    COUNT(*) AS orders,
    ROUND(AVG(gmv), 2) AS aov_inr
FROM orders_delivered
WHERE since_launch = 1
GROUP BY is_night
ORDER BY is_night DESC;
```
</details>

### Q5. On-time % (delivered within promised minutes) for night and day since launch

**Answer:** Night: **80.31%** · Day: **66.58%**

| daypart | on_time_orders | total_orders | on_time_pct |
| --- | --- | --- | --- |
| Night (00:00-04:00 IST) | 23,566 | 29,343 | 80.31 |
| Day (04:00-24:00 IST) | 96,136 | 144,383 | 66.58 |

<details>
<summary>SQL Query (Q5)</summary>

```sql
SELECT
    CASE WHEN is_night = 1 THEN 'Night (00:00-04:00 IST)' ELSE 'Day (04:00-24:00 IST)' END AS daypart,
    SUM(is_on_time) AS on_time_orders,
    COUNT(*) AS total_orders,
    ROUND(100.0 * AVG(is_on_time), 2) AS on_time_pct
FROM orders_delivered
WHERE since_launch = 1
GROUP BY is_night
ORDER BY is_night DESC;
```
</details>

### Q6. Contribution margin per order for night and day orders since launch

**Answer:** Night: **-₹21.52** · Day: **+₹97.17**

| daypart | orders | avg_net_revenue_inr | avg_rider_cost_inr | avg_packaging_cost_inr | avg_night_store_cost_inr | contribution_margin_per_order_inr |
| --- | --- | --- | --- | --- | --- | --- |
| Night (00:00-04:00 IST) | 29,343 | 113.71 | 58.00 | 7.00 | 70.23 | -21.52 |
| Day (04:00-24:00 IST) | 144,383 | 138.99 | 34.81 | 7.00 | 0.00 | 97.17 |

<details>
<summary>SQL Query (Q6)</summary>

```sql
WITH order_var_margin AS (
    SELECT
        o.is_night,
        (cp.gross_margin_on_goods * (o.gmv - o.discount) + o.delivery_fee) AS net_revenue,
        rc.rider_cost_per_order,
        cp.packaging_cost_per_order,
        (cp.gross_margin_on_goods * (o.gmv - o.discount) + o.delivery_fee
         - rc.rider_cost_per_order - cp.packaging_cost_per_order) AS variable_margin
    FROM orders_delivered o
    JOIN cost_rider_by_hour rc ON o.hour_ist = rc.hour
    CROSS JOIN cost_parameters cp
    WHERE o.since_launch = 1
),
store_nights AS (
    SELECT
        COUNT(*) * MAX(cp.night_store_cost_per_store_per_night_inr) AS total_night_store_cost
    FROM stores s
    CROSS JOIN calendar_nights cn
    CROSS JOIN cost_parameters cp
    WHERE s.night_enabled = 1
)
SELECT
    CASE WHEN m.is_night = 1 THEN 'Night (00:00-04:00 IST)' ELSE 'Day (04:00-24:00 IST)' END AS daypart,
    COUNT(*) AS orders,
    ROUND(AVG(m.net_revenue), 2) AS avg_net_revenue_inr,
    ROUND(AVG(m.rider_cost_per_order), 2) AS avg_rider_cost_inr,
    ROUND(AVG(m.packaging_cost_per_order), 2) AS avg_packaging_cost_inr,
    ROUND(CASE WHEN m.is_night = 1 THEN MAX(sn.total_night_store_cost) / COUNT(*) ELSE 0 END, 2) AS avg_night_store_cost_inr,
    ROUND(
        (SUM(m.variable_margin) - CASE WHEN m.is_night = 1 THEN MAX(sn.total_night_store_cost) ELSE 0 END)
        / COUNT(*),
        2
    ) AS contribution_margin_per_order_inr
FROM order_var_margin m
CROSS JOIN store_nights sn
GROUP BY m.is_night
ORDER BY m.is_night DESC;
```
</details>

### Q7. City with the most negative contribution margin per night order

**Answer:** **Hyderabad** (**-₹52.14**/order across 5,061 night orders)

| city | night_orders | store_nights | variable_margin_per_order_inr | night_store_cost_per_order_inr | contribution_margin_per_order_inr |
| --- | --- | --- | --- | --- | --- |
| Hyderabad | 5,061 | 224 | 49.65 | 101.80 | -52.14 |
| Gurugram | 5,239 | 224 | 47.68 | 98.34 | -50.65 |
| Mumbai | 8,973 | 224 | 48.01 | 57.42 | -9.41 |
| Bengaluru | 10,070 | 224 | 49.39 | 51.16 | -1.77 |

<details>
<summary>SQL Query (Q7)</summary>

```sql
WITH city_night_orders AS (
    SELECT
        o.city,
        COUNT(*) AS night_orders,
        SUM(
            cp.gross_margin_on_goods * (o.gmv - o.discount) + o.delivery_fee
            - rc.rider_cost_per_order - cp.packaging_cost_per_order
        ) AS total_variable_margin
    FROM orders_delivered o
    JOIN cost_rider_by_hour rc ON o.hour_ist = rc.hour
    CROSS JOIN cost_parameters cp
    WHERE o.since_launch = 1
      AND o.is_night = 1
    GROUP BY o.city
),
city_store_nights AS (
    SELECT
        s.city,
        COUNT(*) AS store_nights,
        COUNT(*) * MAX(cp.night_store_cost_per_store_per_night_inr) AS total_night_store_cost
    FROM stores s
    CROSS JOIN calendar_nights cn
    CROSS JOIN cost_parameters cp
    WHERE s.night_enabled = 1
    GROUP BY s.city
)
SELECT
    c.city,
    c.night_orders,
    sn.store_nights,
    ROUND(c.total_variable_margin / c.night_orders, 2) AS variable_margin_per_order_inr,
    ROUND(sn.total_night_store_cost / c.night_orders, 2) AS night_store_cost_per_order_inr,
    ROUND((c.total_variable_margin - sn.total_night_store_cost) / c.night_orders, 2) AS contribution_margin_per_order_inr
FROM city_night_orders c
JOIN city_store_nights sn ON c.city = sn.city
ORDER BY contribution_margin_per_order_inr ASC;
```
</details>

### Q8. Night repeat rate (% of night customers since launch placing 2+ night orders)

**Answer:** **85.72%** (7,687 / 8,968 customers)

| repeat_night_customers | total_night_customers | night_repeat_rate_pct |
| --- | --- | --- |
| 7,687.00 | 8,968.00 | 85.72 |

<details>
<summary>SQL Query (Q8)</summary>

```sql
WITH night_customer_counts AS (
    SELECT
        customer_id,
        COUNT(*) AS night_order_count
    FROM orders_delivered
    WHERE since_launch = 1
      AND is_night = 1
    GROUP BY customer_id
)
SELECT
    SUM(CASE WHEN night_order_count >= 2 THEN 1 ELSE 0 END) AS repeat_night_customers,
    COUNT(*) AS total_night_customers,
    ROUND(100.0 * SUM(CASE WHEN night_order_count >= 2 THEN 1 ELSE 0 END) / COUNT(*), 2) AS night_repeat_rate_pct
FROM night_customer_counts;
```
</details>

### Q9. Refund rate (refunded GMV as % of GMV) for night and day since launch

**Answer:** Night: **2.72%** · Day: **1.81%**

| daypart | gross_gmv_inr | refunded_gmv_inr | refund_rate_pct |
| --- | --- | --- | --- |
| Night (00:00-04:00 IST) | 13,940,154.26 | 378,998.28 | 2.72 |
| Day (04:00-24:00 IST) | 83,063,651.18 | 1,503,782.75 | 1.81 |

<details>
<summary>SQL Query (Q9)</summary>

```sql
WITH refund_by_order AS (
    SELECT parent_order_id, SUM(refund_amount) AS refund_amount
    FROM refunds
    GROUP BY parent_order_id
)
SELECT
    CASE WHEN o.is_night = 1 THEN 'Night (00:00-04:00 IST)' ELSE 'Day (04:00-24:00 IST)' END AS daypart,
    ROUND(SUM(o.gmv), 2) AS gross_gmv_inr,
    ROUND(SUM(COALESCE(r.refund_amount, 0)), 2) AS refunded_gmv_inr,
    ROUND(100.0 * SUM(COALESCE(r.refund_amount, 0)) / SUM(o.gmv), 2) AS refund_rate_pct
FROM orders_delivered o
LEFT JOIN refund_by_order r ON o.order_id = r.parent_order_id
WHERE o.since_launch = 1
GROUP BY o.is_night
ORDER BY o.is_night DESC;
```
</details>

### Q10. Duplicate order rows removed

**Answer:** **3,702** duplicate order rows

| duplicate_order_rows_removed |
| --- |
| 3,702 |

<details>
<summary>SQL Query (Q10)</summary>

```sql
SELECT
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_order_rows_removed
FROM raw_orders;
```
</details>

### Q11. Raw rows with timestamps stamped in UTC

**Answer:** **102,224** raw rows

| raw_utc_timestamp_rows |
| --- |
| 102,224 |

<details>
<summary>SQL Query (Q11)</summary>

```sql
SELECT
    SUM(CASE WHEN RIGHT(created_at, 1) = 'Z' THEN 1 ELSE 0 END) AS raw_utc_timestamp_rows
FROM raw_orders;
```
</details>

### Q12. Experiment: night orders per assigned user (free-delivery vs control) & % lift

**Answer:** `free_delivery`: **0.7467** (15,754/21,098) · `control`: **0.6501** (13,589/20,902) · Lift: **+14.85%**

| experiment_group | assigned_users | total_night_orders | night_orders_per_user | pct_lift_vs_control |
| --- | --- | --- | --- | --- |
| free_delivery | 21,098 | 15,754 | 0.7467 | 14.85 |
| control | 20,902 | 13,589 | 0.6501 | 0.0000 |

<details>
<summary>SQL Query (Q12)</summary>

```sql
WITH user_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM orders_delivered
    WHERE since_launch = 1
      AND is_night = 1
    GROUP BY customer_id
),
group_stats AS (
    SELECT
        ea.experiment_group,
        COUNT(*) AS assigned_users,
        SUM(COALESCE(u.night_orders, 0)) AS total_night_orders,
        1.0 * SUM(COALESCE(u.night_orders, 0)) / COUNT(*) AS night_orders_per_user
    FROM experiment_assignment ea
    LEFT JOIN user_night_orders u ON ea.customer_id = u.customer_id
    GROUP BY ea.experiment_group
)
SELECT
    g.experiment_group,
    g.assigned_users,
    g.total_night_orders,
    ROUND(g.night_orders_per_user, 4) AS night_orders_per_user,
    ROUND(
        100.0 * (
            g.night_orders_per_user / (SELECT night_orders_per_user FROM group_stats WHERE experiment_group = 'control') - 1.0
        ),
        2
    ) AS pct_lift_vs_control
FROM group_stats g
ORDER BY g.experiment_group DESC;
```
</details>

