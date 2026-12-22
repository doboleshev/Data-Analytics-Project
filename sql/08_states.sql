-- Выручка и заказы по регионам покупателей.

SELECT
    c.customer_state AS state,
    COUNT(DISTINCT o.order_id) AS orders_count,
    COUNT(DISTINCT c.customer_unique_id) AS customers_count,
    ROUND(SUM(pay.order_payment), 2) AS revenue,
    ROUND(SUM(pay.order_payment) * 1.0 / COUNT(DISTINCT o.order_id), 2) AS avg_check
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
GROUP BY c.customer_state
ORDER BY revenue DESC;
