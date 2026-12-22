-- Топ категорий по выручке. Берём стоимость товаров без доставки.

SELECT
    COALESCE(p.product_category_name, 'Без категории') AS category,
    COUNT(DISTINCT i.order_id) AS orders_count,
    ROUND(SUM(i.price), 2) AS revenue,
    ROUND(AVG(i.price), 2) AS avg_item_price
FROM order_items i
JOIN orders o
    ON o.order_id = i.order_id
JOIN products p
    ON p.product_id = i.product_id
LEFT JOIN category_translation t
    ON t.product_category_name = p.product_category_name
WHERE o.order_status = 'delivered'
GROUP BY category
ORDER BY revenue DESC
LIMIT 15;
