-- ============================================================================
-- Zippto Night Owl — MySQL 8.0 Schema (Day 2)
-- ============================================================================

CREATE DATABASE IF NOT EXISTS zippto_night_owl
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE zippto_night_owl;

-- Drop dependent tables in FK order for clean re-runs
DROP TABLE IF EXISTS refunds;
DROP TABLE IF EXISTS orders_delivered;
DROP TABLE IF EXISTS raw_orders;
DROP TABLE IF EXISTS experiment_assignment;
DROP TABLE IF EXISTS calendar_nights;
DROP TABLE IF EXISTS cost_rider_by_hour;
DROP TABLE IF EXISTS cost_parameters;
DROP TABLE IF EXISTS riders;
DROP TABLE IF EXISTS stores;
DROP TABLE IF EXISTS customers;

-- 1. Dimension Tables
CREATE TABLE customers (
    customer_id VARCHAR(20) PRIMARY KEY,
    city        VARCHAR(32) NOT NULL,
    signup_date DATE        NOT NULL
);

CREATE TABLE stores (
    store_id      VARCHAR(20) PRIMARY KEY,
    city          VARCHAR(32) NOT NULL,
    night_enabled BOOLEAN     NOT NULL
);

CREATE TABLE riders (
    rider_id VARCHAR(20) PRIMARY KEY,
    city     VARCHAR(32) NOT NULL
);

CREATE TABLE experiment_assignment (
    customer_id      VARCHAR(20) PRIMARY KEY,
    experiment_group VARCHAR(32) NOT NULL,
    assigned_at      DATE        NOT NULL,
    CONSTRAINT fk_exp_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

CREATE TABLE cost_rider_by_hour (
    hour                 TINYINT UNSIGNED PRIMARY KEY,
    rider_cost_per_order DECIMAL(10, 2) NOT NULL
);

CREATE TABLE cost_parameters (
    id                                       TINYINT UNSIGNED PRIMARY KEY,
    gross_margin_on_goods                    DECIMAL(6, 4)  NOT NULL,
    packaging_cost_per_order                 DECIMAL(10, 2) NOT NULL,
    night_store_cost_per_store_per_night_inr DECIMAL(10, 2) NOT NULL
);

CREATE TABLE calendar_nights (
    night_date DATE PRIMARY KEY
);

-- 2. Raw Staging Table (verbatim orders.csv for auditable Q10 & Q11)
CREATE TABLE raw_orders (
    raw_row_id        BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    order_id          VARCHAR(32)    NOT NULL,
    customer_id       VARCHAR(32)    NOT NULL,
    store_id          VARCHAR(20)    NOT NULL,
    rider_id          VARCHAR(20)    NOT NULL,
    city              VARCHAR(64)    NOT NULL,
    created_at        VARCHAR(40)    NOT NULL,
    source_system     VARCHAR(32)    NOT NULL,
    status            VARCHAR(20)    NOT NULL,
    gmv               DECIMAL(12, 2) NOT NULL,
    discount          DECIMAL(12, 2) NOT NULL,
    delivery_fee      DECIMAL(10, 2) NOT NULL,
    promo_code        VARCHAR(32)    NULL,
    promised_minutes  INT            NOT NULL,
    delivered_minutes DECIMAL(8, 2)  NULL,
    is_test           VARCHAR(10)    NOT NULL,
    INDEX idx_raw_order_id (order_id),
    INDEX idx_raw_status (status)
);

-- 3. Cleaned Fact Tables
CREATE TABLE orders_delivered (
    order_id          VARCHAR(32)    PRIMARY KEY,
    customer_id       VARCHAR(20)    NOT NULL,
    store_id          VARCHAR(20)    NOT NULL,
    rider_id          VARCHAR(20)    NOT NULL,
    city              VARCHAR(32)    NOT NULL,
    created_at_ist    DATETIME       NOT NULL,
    order_date_ist    DATE           NOT NULL,
    hour_ist          TINYINT        NOT NULL,
    week_num          TINYINT        NOT NULL,
    is_night          TINYINT(1)     NOT NULL,
    since_launch      TINYINT(1)     NOT NULL,
    source_system     VARCHAR(32)    NOT NULL,
    status            VARCHAR(20)    NOT NULL,
    gmv               DECIMAL(12, 2) NOT NULL,
    discount          DECIMAL(12, 2) NOT NULL,
    delivery_fee      DECIMAL(10, 2) NOT NULL,
    promo_code        VARCHAR(32)    NULL,
    promised_minutes  INT            NOT NULL,
    delivered_minutes DECIMAL(8, 2)  NOT NULL,
    is_on_time        TINYINT(1)     NOT NULL,
    CONSTRAINT fk_ord_customer FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    CONSTRAINT fk_ord_store    FOREIGN KEY (store_id)    REFERENCES stores(store_id),
    CONSTRAINT fk_ord_rider    FOREIGN KEY (rider_id)    REFERENCES riders(rider_id),
    INDEX idx_ord_launch_night (since_launch, is_night),
    INDEX idx_ord_city_launch  (city, since_launch),
    INDEX idx_ord_customer     (customer_id),
    INDEX idx_ord_store_date   (store_id, order_date_ist)
);

CREATE TABLE refunds (
    refund_order_id VARCHAR(32)    PRIMARY KEY,
    parent_order_id VARCHAR(32)    NOT NULL,
    customer_id     VARCHAR(20)    NOT NULL,
    store_id        VARCHAR(20)    NOT NULL,
    city            VARCHAR(32)    NOT NULL,
    created_at_ist  DATETIME       NOT NULL,
    refund_amount   DECIMAL(12, 2) NOT NULL,
    raw_gmv         DECIMAL(12, 2) NOT NULL,
    CONSTRAINT fk_ref_parent FOREIGN KEY (parent_order_id) REFERENCES orders_delivered(order_id),
    INDEX idx_ref_parent (parent_order_id)
);
