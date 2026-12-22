-- Когортный retention: доля клиентов когорты, которые вернулись через N месяцев.
-- Клиент = customer_unique_id, потому что customer_id выдаётся заново на каждый заказ.

WITH delivered AS (
    SELECT
        c.customer_unique_id,
        date(o.order_purchase_timestamp, 'start of month') AS order_month
    FROM orders o
    JOIN customers c
        ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
      AND o.order_purchase_timestamp IS NOT NULL
    GROUP BY c.customer_unique_id, date(o.order_purchase_timestamp, 'start of month')
),
cohorts AS (
    SELECT
        customer_unique_id,
        MIN(order_month) AS cohort_month
    FROM delivered
    GROUP BY customer_unique_id
),
activity AS (
    SELECT
        d.customer_unique_id,
        c.cohort_month,
        d.order_month,
        (
            (CAST(strftime('%Y', d.order_month) AS INTEGER) - CAST(strftime('%Y', c.cohort_month) AS INTEGER)) * 12
            + (CAST(strftime('%m', d.order_month) AS INTEGER) - CAST(strftime('%m', c.cohort_month) AS INTEGER))
        ) AS month_index
    FROM delivered d
    JOIN cohorts c
        ON c.customer_unique_id = d.customer_unique_id
),
cohort_size AS (
    SELECT cohort_month, COUNT(DISTINCT customer_unique_id) AS customers
    FROM cohorts
    GROUP BY cohort_month
)
SELECT
    a.cohort_month,
    a.month_index,
    cs.customers AS cohort_customers,
    COUNT(DISTINCT a.customer_unique_id) AS active_customers,
    ROUND(
        100.0 * COUNT(DISTINCT a.customer_unique_id) / cs.customers,
        2
    ) AS retention_pct
FROM activity a
JOIN cohort_size cs
    ON cs.cohort_month = a.cohort_month
GROUP BY a.cohort_month, a.month_index, cs.customers
ORDER BY a.cohort_month, a.month_index;
