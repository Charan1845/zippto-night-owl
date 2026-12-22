-- ============================================================================
-- Zippto Night Owl — Pure MySQL 8.0 Cleaning Pipeline (Day 2)
-- Transforms raw_orders -> orders_delivered, refunds, and calendar_nights
-- ============================================================================

USE zippto_night_owl;

TRUNCATE TABLE refunds;
DELETE FROM orders_delivered;
TRUNCATE TABLE calendar_nights;

-- 1. Populate all 56 calendar nights since launch (2026-09-28 .. 2026-11-22 IST)
INSERT INTO calendar_nights (night_date)
WITH RECURSIVE dates AS (
    SELECT DATE('2026-09-28') AS d
    UNION ALL
    SELECT DATE_ADD(d, INTERVAL 1 DAY)
    FROM dates
    WHERE d < DATE('2026-11-22')
)
SELECT d FROM dates;

-- 2. Populate clean DELIVERED orders
--    Order of operations:
--      a) Normalize city spellings to canonical 4-city names
--      b) Convert UTC ('...Z') timestamps to IST (+05:30 = +330 minutes)
--      c) Deduplicate deterministically on order_id (prefer 'app' over 'legacy_pos')
--      d) Exclude test orders (is_test = 'True')
--      e) Keep status = 'DELIVERED'
INSERT INTO orders_delivered (
    order_id, customer_id, store_id, rider_id, city,
    created_at_ist, order_date_ist, hour_ist, week_num,
    is_night, since_launch, source_system, status,
    gmv, discount, delivery_fee, promo_code,
    promised_minutes, delivered_minutes, is_on_time
)
WITH normalized AS (
    SELECT
        order_id,
        customer_id,
        store_id,
        rider_id,
        CASE LOWER(TRIM(city))
            WHEN 'bengaluru' THEN 'Bengaluru'
            WHEN 'bangalore' THEN 'Bengaluru'
            WHEN 'blr'       THEN 'Bengaluru'
            WHEN 'mumbai'    THEN 'Mumbai'
            WHEN 'bombay'    THEN 'Mumbai'
            WHEN 'gurugram'  THEN 'Gurugram'
            WHEN 'gurgaon'   THEN 'Gurugram'
            WHEN 'hyderabad' THEN 'Hyderabad'
            WHEN 'hyd'       THEN 'Hyderabad'
            ELSE TRIM(city)
        END AS city_clean,
        CASE
            WHEN RIGHT(created_at, 1) = 'Z' THEN
                DATE_ADD(
                    STR_TO_DATE(REPLACE(LEFT(created_at, 19), 'T', ' '), '%Y-%m-%d %H:%i:%s'),
                    INTERVAL 330 MINUTE
                )
            ELSE
                STR_TO_DATE(LEFT(created_at, 19), '%Y-%m-%d %H:%i:%s')
        END AS created_at_ist,
        source_system,
        status,
        gmv,
        discount,
        delivery_fee,
        NULLIF(TRIM(promo_code), '') AS promo_code,
        promised_minutes,
        delivered_minutes,
        LOWER(TRIM(is_test)) AS is_test_norm,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY CASE WHEN source_system = 'app' THEN 0 ELSE 1 END, raw_row_id
        ) AS rn
    FROM raw_orders
)
SELECT
    order_id,
    customer_id,
    store_id,
    rider_id,
    city_clean,
    created_at_ist,
    DATE(created_at_ist) AS order_date_ist,
    HOUR(created_at_ist) AS hour_ist,
    FLOOR(DATEDIFF(DATE(created_at_ist), DATE('2026-08-03')) / 7) + 1 AS week_num,
    CASE WHEN HOUR(created_at_ist) BETWEEN 0 AND 3 THEN 1 ELSE 0 END AS is_night,
    CASE WHEN created_at_ist >= TIMESTAMP('2026-09-28 00:00:00') THEN 1 ELSE 0 END AS since_launch,
    source_system,
    status,
    gmv,
    discount,
    delivery_fee,
    promo_code,
    promised_minutes,
    delivered_minutes,
    CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END AS is_on_time
FROM normalized
WHERE rn = 1
  AND is_test_norm NOT IN ('true', '1')
  AND status = 'DELIVERED';

-- 3. Populate dedicated refunds table linked to parent_order_id
--    Note: Refunds are stamped +6h after their parent order; downstream queries
--    always attribute refunds to the parent order's timestamp and day/night window.
INSERT INTO refunds (
    refund_order_id, parent_order_id, customer_id, store_id, city,
    created_at_ist, refund_amount, raw_gmv
)
WITH normalized_refunds AS (
    SELECT
        order_id,
        LEFT(order_id, CHAR_LENGTH(order_id) - 2) AS parent_order_id,
        customer_id,
        store_id,
        CASE LOWER(TRIM(city))
            WHEN 'bengaluru' THEN 'Bengaluru'
            WHEN 'bangalore' THEN 'Bengaluru'
            WHEN 'blr'       THEN 'Bengaluru'
            WHEN 'mumbai'    THEN 'Mumbai'
            WHEN 'bombay'    THEN 'Mumbai'
            WHEN 'gurugram'  THEN 'Gurugram'
            WHEN 'gurgaon'   THEN 'Gurugram'
            WHEN 'hyderabad' THEN 'Hyderabad'
            WHEN 'hyd'       THEN 'Hyderabad'
            ELSE TRIM(city)
        END AS city_clean,
        CASE
            WHEN RIGHT(created_at, 1) = 'Z' THEN
                DATE_ADD(
                    STR_TO_DATE(REPLACE(LEFT(created_at, 19), 'T', ' '), '%Y-%m-%d %H:%i:%s'),
                    INTERVAL 330 MINUTE
                )
            ELSE
                STR_TO_DATE(LEFT(created_at, 19), '%Y-%m-%d %H:%i:%s')
        END AS created_at_ist,
        -gmv AS refund_amount,
        gmv  AS raw_gmv,
        LOWER(TRIM(is_test)) AS is_test_norm,
        ROW_NUMBER() OVER (
            PARTITION BY order_id
            ORDER BY CASE WHEN source_system = 'app' THEN 0 ELSE 1 END, raw_row_id
        ) AS rn
    FROM raw_orders
    WHERE status = 'REFUNDED'
)
SELECT
    order_id,
    parent_order_id,
    customer_id,
    store_id,
    city_clean,
    created_at_ist,
    refund_amount,
    raw_gmv
FROM normalized_refunds
WHERE rn = 1
  AND is_test_norm NOT IN ('true', '1');
