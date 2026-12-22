-- Ключевые KPI: выручка, число заказов, клиенты, средний чек.
-- Выручка = сумма платежей по доставленным заказам.

WITH delivered AS (
    SELECT
        o.order_id,
        c.customer_unique_id,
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
)
SELECT
    ROUND(SUM(order_payment), 2) AS revenue,
    COUNT(DISTINCT order_id) AS orders_count,
    COUNT(DISTINCT customer_unique_id) AS customers_count,
    ROUND(SUM(order_payment) * 1.0 / COUNT(DISTINCT order_id), 2) AS avg_check,
    ROUND(SUM(order_payment) * 1.0 / COUNT(DISTINCT customer_unique_id), 2) AS revenue_per_customer
FROM delivered;
