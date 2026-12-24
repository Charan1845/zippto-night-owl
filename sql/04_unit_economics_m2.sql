USE zippto_night_owl;

WITH order_margins AS (
    SELECT
        o.order_id,
        o.city,
        o.store_id,
        o.week_num,
        o.hour_ist,
        o.is_night,
        CASE
            WHEN o.hour_ist BETWEEN 0 AND 3 THEN 'Night (00-04)'
            WHEN o.hour_ist BETWEEN 4 AND 5 THEN 'Early Morning (04-06)'
            WHEN o.hour_ist BETWEEN 6 AND 21 THEN 'Day (06-22)'
            ELSE 'Late Evening (22-24)'
        END AS hour_band,
        o.gmv,
        o.discount,
        o.delivery_fee,
        cp.gross_margin_on_goods * (o.gmv - o.discount) AS goods_margin,
        cp.gross_margin_on_goods * (o.gmv - o.discount) + o.delivery_fee AS net_revenue,
        rc.rider_cost_per_order AS rider_cost,
        cp.packaging_cost_per_order AS packaging_cost,
        cp.gross_margin_on_goods * (o.gmv - o.discount) + o.delivery_fee
            - rc.rider_cost_per_order - cp.packaging_cost_per_order AS variable_margin
    FROM orders_delivered o
    JOIN cost_rider_by_hour rc ON o.hour_ist = rc.hour
    CROSS JOIN cost_parameters cp
    WHERE o.since_launch = 1
),
night_store_cost_total AS (
    SELECT COUNT(*) * MAX(cp.night_store_cost_per_store_per_night_inr) AS total_store_cost
    FROM stores s
    CROSS JOIN calendar_nights cn
    CROSS JOIN cost_parameters cp
    WHERE s.night_enabled = 1
)
SELECT
    m.hour_band,
    COUNT(*) AS orders,
    ROUND(AVG(m.gmv), 2) AS avg_gmv,
    ROUND(AVG(m.discount), 2) AS avg_discount,
    ROUND(AVG(m.goods_margin), 2) AS avg_goods_margin,
    ROUND(AVG(m.delivery_fee), 2) AS avg_delivery_fee,
    ROUND(AVG(m.net_revenue), 2) AS avg_net_revenue,
    ROUND(AVG(m.rider_cost), 2) AS avg_rider_cost,
    ROUND(AVG(m.packaging_cost), 2) AS avg_packaging_cost,
    ROUND(AVG(m.variable_margin), 2) AS avg_variable_margin,
    ROUND(CASE WHEN m.hour_band = 'Night (00-04)' THEN MAX(sc.total_store_cost) / COUNT(*) ELSE 0 END, 2) AS avg_store_cost,
    ROUND(
        (SUM(m.variable_margin) - CASE WHEN m.hour_band = 'Night (00-04)' THEN MAX(sc.total_store_cost) ELSE 0 END) / COUNT(*),
        2
    ) AS contribution_margin_per_order
FROM order_margins m
CROSS JOIN night_store_cost_total sc
GROUP BY m.hour_band
ORDER BY FIELD(m.hour_band, 'Night (00-04)', 'Early Morning (04-06)', 'Day (06-22)', 'Late Evening (22-24)');

WITH city_orders AS (
    SELECT
        o.city,
        o.is_night,
        o.gmv,
        o.discount,
        o.delivery_fee,
        cp.gross_margin_on_goods * (o.gmv - o.discount) + o.delivery_fee AS net_revenue,
        rc.rider_cost_per_order AS rider_cost,
        cp.packaging_cost_per_order AS packaging_cost,
        cp.gross_margin_on_goods * (o.gmv - o.discount) + o.delivery_fee
            - rc.rider_cost_per_order - cp.packaging_cost_per_order AS variable_margin
    FROM orders_delivered o
    JOIN cost_rider_by_hour rc ON o.hour_ist = rc.hour
    CROSS JOIN cost_parameters cp
    WHERE o.since_launch = 1
),
city_store_cost AS (
    SELECT
        s.city,
        COUNT(*) AS store_nights,
        COUNT(*) * MAX(cp.night_store_cost_per_store_per_night_inr) AS total_store_cost
    FROM stores s
    CROSS JOIN calendar_nights cn
    CROSS JOIN cost_parameters cp
    WHERE s.night_enabled = 1
    GROUP BY s.city
)
SELECT
    c.city,
    CASE WHEN c.is_night = 1 THEN 'Night' ELSE 'Day' END AS daypart,
    COUNT(*) AS orders,
    ROUND(AVG(c.gmv), 2) AS avg_gmv,
    ROUND(AVG(c.net_revenue), 2) AS avg_net_revenue,
    ROUND(AVG(c.variable_margin), 2) AS avg_variable_margin,
    ROUND(CASE WHEN c.is_night = 1 THEN MAX(sc.total_store_cost) / COUNT(*) ELSE 0 END, 2) AS avg_store_cost,
    ROUND(
        (SUM(c.variable_margin) - CASE WHEN c.is_night = 1 THEN MAX(sc.total_store_cost) ELSE 0 END) / COUNT(*),
        2
    ) AS contribution_margin_per_order
FROM city_orders c
JOIN city_store_cost sc ON c.city = sc.city
GROUP BY c.city, c.is_night
ORDER BY c.is_night DESC, contribution_margin_per_order ASC;

WITH night_by_week AS (
    SELECT
        o.week_num,
        COUNT(*) AS orders,
        SUM(
            cp.gross_margin_on_goods * (o.gmv - o.discount) + o.delivery_fee
            - rc.rider_cost_per_order - cp.packaging_cost_per_order
        ) AS total_variable_margin
    FROM orders_delivered o
    JOIN cost_rider_by_hour rc ON o.hour_ist = rc.hour
    CROSS JOIN cost_parameters cp
    WHERE o.since_launch = 1
      AND o.is_night = 1
    GROUP BY o.week_num
),
weekly_store_cost AS (
    SELECT COUNT(*) * 7 * MAX(cp.night_store_cost_per_store_per_night_inr) AS weekly_fixed_cost
    FROM stores s
    CROSS JOIN cost_parameters cp
    WHERE s.night_enabled = 1
)
SELECT
    w.week_num,
    w.orders,
    ROUND(w.total_variable_margin / w.orders, 2) AS avg_variable_margin,
    ROUND(sc.weekly_fixed_cost / w.orders, 2) AS avg_store_cost,
    ROUND((w.total_variable_margin - sc.weekly_fixed_cost) / w.orders, 2) AS contribution_margin_per_order
FROM night_by_week w
CROSS JOIN weekly_store_cost sc
ORDER BY w.week_num;

WITH night_exp AS (
    SELECT
        o.city,
        ea.experiment_group,
        COUNT(*) AS orders,
        AVG(o.gmv) AS avg_gmv,
        AVG(o.delivery_fee) AS avg_delivery_fee,
        AVG(
            cp.gross_margin_on_goods * (o.gmv - o.discount) + o.delivery_fee
            - rc.rider_cost_per_order - cp.packaging_cost_per_order
        ) AS avg_variable_margin
    FROM orders_delivered o
    JOIN experiment_assignment ea ON o.customer_id = ea.customer_id
    JOIN cost_rider_by_hour rc ON o.hour_ist = rc.hour
    CROSS JOIN cost_parameters cp
    WHERE o.since_launch = 1
      AND o.is_night = 1
    GROUP BY o.city, ea.experiment_group
),
city_fixed_per_order AS (
    SELECT
        o.city,
        (COUNT(DISTINCT s.store_id) * 56 * MAX(cp.night_store_cost_per_store_per_night_inr)) / COUNT(*) AS fixed_cost_per_order
    FROM orders_delivered o
    JOIN stores s ON o.city = s.city AND s.night_enabled = 1
    CROSS JOIN cost_parameters cp
    WHERE o.since_launch = 1
      AND o.is_night = 1
    GROUP BY o.city
)
SELECT
    e.city,
    e.experiment_group,
    e.orders,
    ROUND(e.avg_gmv, 2) AS avg_gmv,
    ROUND(e.avg_delivery_fee, 2) AS avg_delivery_fee,
    ROUND(e.avg_variable_margin, 2) AS avg_variable_margin,
    ROUND(f.fixed_cost_per_order, 2) AS allocated_store_cost,
    ROUND(e.avg_variable_margin - f.fixed_cost_per_order, 2) AS contribution_margin_per_order
FROM night_exp e
JOIN city_fixed_per_order f ON e.city = f.city
ORDER BY e.city, e.experiment_group;
