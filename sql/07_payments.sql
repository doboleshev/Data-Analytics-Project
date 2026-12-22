-- Структура оплат: каким способом платят и какую выручку это даёт.

SELECT
    p.payment_type,
    COUNT(*) AS payments_count,
    ROUND(SUM(p.payment_value), 2) AS revenue,
    ROUND(AVG(p.payment_installments), 2) AS avg_installments
FROM order_payments p
JOIN orders o
    ON o.order_id = p.order_id
WHERE o.order_status = 'delivered'
GROUP BY p.payment_type
ORDER BY revenue DESC;
