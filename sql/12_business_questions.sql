-- Zippto Night Owl: 12 business questions
-- SQLite queries. First load the CSV files into these tables:
-- raw_orders, stores, experiment_assignment and rider_cost.
-- Night means 00:00 to 04:00 IST. Since launch means 28 Sep 2026 or later.
-- Refunds are counted with the original order, not with the refund row time.
-- I did this because every refund row is 6 hours after the original order.

-- Raw orders table, same columns as orders.csv
CREATE TABLE IF NOT EXISTS raw_orders (
    order_id TEXT,
    customer_id TEXT,
    store_id TEXT,
    rider_id TEXT,
    city TEXT,
    created_at TEXT,
    source_system TEXT,
    status TEXT,
    gmv REAL,
    discount REAL,
    delivery_fee REAL,
    promo_code TEXT,
    promised_minutes INTEGER,
    delivered_minutes REAL,
    is_test TEXT
);

CREATE TABLE IF NOT EXISTS stores (
    store_id TEXT,
    city TEXT,
    night_enabled TEXT
);

CREATE TABLE IF NOT EXISTS experiment_assignment (
    customer_id TEXT,
    experiment_group TEXT,
    assigned_at TEXT
);

CREATE TABLE IF NOT EXISTS rider_cost (
    hour INTEGER,
    rider_cost_per_order REAL
);

-- Indexes make the duplicate check and refund join faster.
CREATE INDEX IF NOT EXISTS idx_raw_orders_order_id ON raw_orders(order_id);
CREATE INDEX IF NOT EXISTS idx_raw_orders_customer_id ON raw_orders(customer_id);

-- First fix city names and time, then remove duplicate order_id rows
-- and test orders. legacy_pos time is UTC, so I add 5 hours 30 minutes.
DROP VIEW IF EXISTS cleaned_orders;
DROP VIEW IF EXISTS cleaned_base;

CREATE VIEW cleaned_base AS
WITH fixed AS (
    SELECT
        *,
        CASE lower(trim(city))
            WHEN 'bengaluru' THEN 'Bengaluru'
            WHEN 'bangalore' THEN 'Bengaluru'
            WHEN 'blr' THEN 'Bengaluru'
            WHEN 'mumbai' THEN 'Mumbai'
            WHEN 'bombay' THEN 'Mumbai'
            WHEN 'gurugram' THEN 'Gurugram'
            WHEN 'gurgaon' THEN 'Gurugram'
            WHEN 'hyderabad' THEN 'Hyderabad'
            WHEN 'hyd' THEN 'Hyderabad'
            ELSE trim(city)
        END AS city_clean,
        CASE
            WHEN source_system = 'legacy_pos'
                THEN datetime(created_at, '+5 hours', '+30 minutes')
            ELSE datetime(created_at)
        END AS created_ist,
        CASE
            WHEN status = 'REFUNDED'
                THEN substr(order_id, 1, length(order_id) - 2)
            ELSE order_id
        END AS base_order_id,
        ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY created_at) AS rn
    FROM raw_orders
)
SELECT *
FROM fixed
WHERE rn = 1
  AND lower(CAST(is_test AS TEXT)) NOT IN ('true', '1');

-- Join refunds back to the original delivered order.
-- This gives the correct city, night/day and launch date for a refund.
CREATE VIEW cleaned_orders AS
SELECT
    c.*,
    CAST(strftime('%H', c.created_ist) AS INTEGER) AS order_hour,
    CASE WHEN CAST(strftime('%H', c.created_ist) AS INTEGER) < 4
         THEN 1 ELSE 0 END AS is_night,
    CASE WHEN c.created_ist >= '2026-09-28 00:00:00'
         THEN 1 ELSE 0 END AS since_launch,
    o.city_clean AS original_city,
    o.created_ist AS original_created_ist,
    CASE WHEN CAST(strftime('%H', o.created_ist) AS INTEGER) < 4
         THEN 1 ELSE 0 END AS original_is_night,
    CASE WHEN o.created_ist >= '2026-09-28 00:00:00'
         THEN 1 ELSE 0 END AS original_since_launch
FROM cleaned_base c
LEFT JOIN cleaned_base o
    ON c.status = 'REFUNDED'
   AND c.base_order_id = o.order_id
   AND o.status = 'DELIVERED';

-- Q1. Delivered orders after cleaning, all 16 weeks
SELECT COUNT(*) AS delivered_orders
FROM cleaned_orders
WHERE status = 'DELIVERED';

-- Q2. Net GMV by city since launch
-- Refund GMV is negative, so I add it to delivered GMV.
WITH delivered AS (
    SELECT city_clean AS city, SUM(gmv) AS gmv
    FROM cleaned_orders
    WHERE status = 'DELIVERED' AND since_launch = 1
    GROUP BY city_clean
),
refunds AS (
    SELECT original_city AS city, SUM(gmv) AS refund_gmv
    FROM cleaned_orders
    WHERE status = 'REFUNDED' AND original_since_launch = 1
    GROUP BY original_city
)
SELECT
    d.city,
    ROUND(d.gmv + COALESCE(r.refund_gmv, 0), 2) AS net_gmv
FROM delivered d
LEFT JOIN refunds r ON d.city = r.city
ORDER BY net_gmv DESC;

-- Q3. Night order share since launch
SELECT
    COUNT(*) AS orders_since_launch,
    SUM(is_night) AS night_orders,
    ROUND(100.0 * SUM(is_night) / COUNT(*), 2) AS night_share_pct
FROM cleaned_orders
WHERE status = 'DELIVERED' AND since_launch = 1;

-- Q4. Average order value for night and day
SELECT
    CASE WHEN is_night = 1 THEN 'night' ELSE 'day' END AS order_type,
    COUNT(*) AS orders,
    ROUND(AVG(gmv), 2) AS avg_order_value
FROM cleaned_orders
WHERE status = 'DELIVERED' AND since_launch = 1
GROUP BY is_night
ORDER BY is_night DESC;

-- Q5. On-time percentage for night and day
SELECT
    CASE WHEN is_night = 1 THEN 'night' ELSE 'day' END AS order_type,
    COUNT(*) AS orders,
    ROUND(100.0 * AVG(delivered_minutes <= promised_minutes), 2) AS on_time_pct
FROM cleaned_orders
WHERE status = 'DELIVERED' AND since_launch = 1
GROUP BY is_night
ORDER BY is_night DESC;

-- Q6. Contribution margin per order for night and day
-- Net revenue = 22% of (GMV - discount) + delivery fee.
-- Night store cost is for all 16 night stores and all 56 nights,
-- even if a store-night had no orders.
WITH order_margin AS (
    SELECT
        c.is_night,
        0.22 * (c.gmv - c.discount) + c.delivery_fee AS net_revenue,
        r.rider_cost_per_order
    FROM cleaned_orders c
    JOIN rider_cost r
        ON CAST(strftime('%H', c.created_ist) AS INTEGER) = r.hour
    WHERE c.status = 'DELIVERED' AND c.since_launch = 1
),
store_cost AS (
    SELECT
        (SELECT COUNT(*) FROM stores
         WHERE lower(CAST(night_enabled AS TEXT)) IN ('true', '1'))
        * (julianday(date((SELECT MAX(created_ist) FROM cleaned_orders
                           WHERE status = 'DELIVERED' AND since_launch = 1)))
           - julianday('2026-09-28') + 1)
        * 2300.0 AS total_night_store_cost
)
SELECT
    CASE WHEN o.is_night = 1 THEN 'night' ELSE 'day' END AS order_type,
    COUNT(*) AS orders,
    ROUND(AVG(o.net_revenue), 2) AS net_revenue_per_order,
    ROUND(AVG(o.rider_cost_per_order), 2) AS rider_cost_per_order,
    7.0 AS packaging_cost_per_order,
    ROUND(CASE WHEN o.is_night = 1
               THEN (SELECT total_night_store_cost FROM store_cost) / COUNT(*)
               ELSE 0 END, 2) AS night_store_cost_per_order,
    ROUND(
        AVG(o.net_revenue)
        - AVG(o.rider_cost_per_order)
        - 7.0
        - CASE WHEN o.is_night = 1
               THEN (SELECT total_night_store_cost FROM store_cost) / COUNT(*)
               ELSE 0 END,
        2
    ) AS contribution_margin_per_order
FROM order_margin o
GROUP BY o.is_night
ORDER BY o.is_night DESC;

-- Q7. City with the most negative margin per night order
WITH nights AS (
    SELECT julianday(date(MAX(created_ist))) - julianday('2026-09-28') + 1 AS n_nights
    FROM cleaned_orders
    WHERE status = 'DELIVERED' AND since_launch = 1
),
city_orders AS (
    SELECT
        c.city_clean AS city,
        COUNT(*) AS night_orders,
        AVG(0.22 * (c.gmv - c.discount) + c.delivery_fee) AS net_revenue,
        AVG(r.rider_cost_per_order) AS rider_cost
    FROM cleaned_orders c
    JOIN rider_cost r
        ON CAST(strftime('%H', c.created_ist) AS INTEGER) = r.hour
    WHERE c.status = 'DELIVERED'
      AND c.since_launch = 1
      AND c.is_night = 1
    GROUP BY c.city_clean
),
city_stores AS (
    SELECT city, COUNT(*) AS night_stores
    FROM stores
    WHERE lower(CAST(night_enabled AS TEXT)) IN ('true', '1')
    GROUP BY city
)
SELECT
    o.city,
    o.night_orders,
    ROUND(1.0 * o.night_orders / (s.night_stores * n.n_nights), 2)
        AS orders_per_store_night,
    ROUND(
        o.net_revenue - o.rider_cost - 7.0
        - (s.night_stores * n.n_nights * 2300.0 / o.night_orders),
        2
    ) AS contribution_margin_per_night_order
FROM city_orders o
JOIN city_stores s ON o.city = s.city
CROSS JOIN nights n
ORDER BY contribution_margin_per_night_order ASC;

-- Q8. Night repeat rate
WITH night_customers AS (
    SELECT customer_id, COUNT(*) AS night_orders
    FROM cleaned_orders
    WHERE status = 'DELIVERED'
      AND since_launch = 1
      AND is_night = 1
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS night_customers,
    SUM(night_orders >= 2) AS repeat_customers,
    ROUND(100.0 * AVG(night_orders >= 2), 2) AS night_repeat_rate_pct
FROM night_customers;

-- Q9. Refund rate for night and day
-- A refund is counted in the same night/day group as its original order.
WITH delivered AS (
    SELECT is_night, SUM(gmv) AS gmv
    FROM cleaned_orders
    WHERE status = 'DELIVERED' AND since_launch = 1
    GROUP BY is_night
),
refunds AS (
    SELECT original_is_night AS is_night, -SUM(gmv) AS refunded_gmv
    FROM cleaned_orders
    WHERE status = 'REFUNDED' AND original_since_launch = 1
    GROUP BY original_is_night
)
SELECT
    CASE WHEN d.is_night = 1 THEN 'night' ELSE 'day' END AS order_type,
    ROUND(d.gmv, 2) AS gmv,
    ROUND(r.refunded_gmv, 2) AS refunded_gmv,
    ROUND(100.0 * r.refunded_gmv / d.gmv, 2) AS refund_rate_pct
FROM delivered d
JOIN refunds r ON d.is_night = r.is_night
ORDER BY d.is_night DESC;

-- Q10. Duplicate order rows removed
SELECT COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_rows_removed
FROM raw_orders;

-- Q11. Raw rows with UTC timestamps
SELECT COUNT(*) AS utc_rows
FROM raw_orders
WHERE source_system = 'legacy_pos'
  AND substr(created_at, length(created_at), 1) = 'Z';

-- Q12. Night orders per assigned user, free delivery vs control
-- All assigned users are in the denominator, even if they never ordered.
WITH assigned AS (
    SELECT experiment_group, COUNT(*) AS assigned_users
    FROM experiment_assignment
    GROUP BY experiment_group
),
night_orders AS (
    SELECT e.experiment_group, COUNT(*) AS night_orders
    FROM cleaned_orders c
    JOIN experiment_assignment e ON c.customer_id = e.customer_id
    WHERE c.status = 'DELIVERED'
      AND c.since_launch = 1
      AND c.is_night = 1
    GROUP BY e.experiment_group
),
result AS (
    SELECT
        a.experiment_group,
        a.assigned_users,
        n.night_orders,
        1.0 * n.night_orders / a.assigned_users AS orders_per_assigned_user
    FROM assigned a
    JOIN night_orders n ON a.experiment_group = n.experiment_group
)
SELECT
    experiment_group,
    assigned_users,
    night_orders,
    ROUND(orders_per_assigned_user, 4) AS night_orders_per_assigned_user,
    ROUND(
        100.0 * (
            orders_per_assigned_user
            / (SELECT orders_per_assigned_user FROM result
               WHERE experiment_group = 'control') - 1
        ),
        2
    ) AS lift_vs_control_pct
FROM result
ORDER BY experiment_group DESC;
