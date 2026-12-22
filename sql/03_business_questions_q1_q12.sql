-- ============================================================================
-- Zippto Night Owl — Audited SQL Answers for Business Questions Q1–Q12 (M3)
-- Dialect: MySQL 8.0 (ANSI-compatible CTEs)
-- Definitions:
--   * Night        = 00:00 <= created_at_ist < 04:00 IST (hour_ist IN 0,1,2,3)
--   * Since launch = created_at_ist >= '2026-09-28 00:00:00' IST (Weeks 9–16)
--   * Refunds      = joined on parent_order_id = order_id so refund attribution
--                    inherits the parent order's launch/day/night classification
-- ============================================================================

USE zippto_night_owl;

-- ----------------------------------------------------------------------------
-- Q1: How many delivered orders are there after cleaning (all 16 weeks)?
-- ----------------------------------------------------------------------------
SELECT COUNT(*) AS clean_delivered_orders_16w
FROM orders_delivered;

-- ----------------------------------------------------------------------------
-- Q2: What is the net GMV (GMV minus refunds) by city since launch? Rank cities.
-- ----------------------------------------------------------------------------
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

-- ----------------------------------------------------------------------------
-- Q3: What share of orders since launch are night orders (%)?
-- ----------------------------------------------------------------------------
SELECT
    SUM(is_night) AS night_orders,
    COUNT(*) AS total_orders_since_launch,
    ROUND(100.0 * SUM(is_night) / COUNT(*), 2) AS night_order_share_pct
FROM orders_delivered
WHERE since_launch = 1;

-- ----------------------------------------------------------------------------
-- Q4: Average order value (GMV) of night and day orders since launch
-- ----------------------------------------------------------------------------
SELECT
    CASE WHEN is_night = 1 THEN 'Night (00:00-04:00 IST)' ELSE 'Day (04:00-24:00 IST)' END AS daypart,
    COUNT(*) AS orders,
    ROUND(AVG(gmv), 2) AS aov_inr
FROM orders_delivered
WHERE since_launch = 1
GROUP BY is_night
ORDER BY is_night DESC;

-- ----------------------------------------------------------------------------
-- Q5: On-time % (delivered within promised minutes) for night & day since launch
-- ----------------------------------------------------------------------------
SELECT
    CASE WHEN is_night = 1 THEN 'Night (00:00-04:00 IST)' ELSE 'Day (04:00-24:00 IST)' END AS daypart,
    SUM(is_on_time) AS on_time_orders,
    COUNT(*) AS total_orders,
    ROUND(100.0 * AVG(is_on_time), 2) AS on_time_pct
FROM orders_delivered
WHERE since_launch = 1
GROUP BY is_night
ORDER BY is_night DESC;

-- ----------------------------------------------------------------------------
-- Q6: Contribution margin per order for night and day orders since launch
--     Net revenue = 22% * (GMV - discount) + delivery_fee
--     Variable costs = rider_cost_per_order + packaging_cost (INR 7)
--     Fixed night store cost = INR 2,300 per night-enabled store per night
--     across ALL calendar nights since launch (including 0-order store-nights)
-- ----------------------------------------------------------------------------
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

-- ----------------------------------------------------------------------------
-- Q7: Which city has the most negative contribution margin per night order?
-- ----------------------------------------------------------------------------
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

-- ----------------------------------------------------------------------------
-- Q8: Night repeat rate (% of customers with >=1 night order who placed >=2)
-- ----------------------------------------------------------------------------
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

-- ----------------------------------------------------------------------------
-- Q9: Refund rate (refunded GMV as % of GMV) for night & day since launch
-- ----------------------------------------------------------------------------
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

-- ----------------------------------------------------------------------------
-- Q10: How many duplicate order rows did you remove?
-- ----------------------------------------------------------------------------
SELECT
    COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_order_rows_removed
FROM raw_orders;

-- ----------------------------------------------------------------------------
-- Q11: How many raw rows have timestamps stamped in UTC?
-- ----------------------------------------------------------------------------
SELECT
    SUM(CASE WHEN RIGHT(created_at, 1) = 'Z' THEN 1 ELSE 0 END) AS raw_utc_timestamp_rows
FROM raw_orders;

-- ----------------------------------------------------------------------------
-- Q12: Experiment — night orders per assigned user (free_delivery vs control)
--      since launch, and % lift
-- ----------------------------------------------------------------------------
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
