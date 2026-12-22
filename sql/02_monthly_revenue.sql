-- Выручка, число заказов и средний чек по месяцам.

WITH delivered AS (
    SELECT
        o.order_id,
        c.customer_unique_id,
        strftime('%Y-%m', o.order_purchase_timestamp) AS month,
        pay.order_payment
    FROM orders o
    JOIN customers c
        ON c.customer_id = o.customer_id
    JOIN (
        SELECT order_id, SUM(payment_value) AS order_payment
        FROM order_payments
        GROUP BY order_id
    ) pay
        ON pay.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_purchase_timestamp IS NOT NULL
)
SELECT
    month,
    COUNT(DISTINCT order_id) AS orders_count,
    COUNT(DISTINCT customer_unique_id) AS customers_count,
    ROUND(SUM(order_payment), 2) AS revenue,
    ROUND(SUM(order_payment) * 1.0 / COUNT(DISTINCT order_id), 2) AS avg_check
FROM delivered
GROUP BY month
ORDER BY month;
