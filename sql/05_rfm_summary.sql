-- Сводка по RFM-сегментам: размер сегмента, выручка, средний чек клиента.

WITH snapshot AS (
    SELECT date(MAX(order_purchase_timestamp), '+1 day') AS snapshot_date
    FROM orders
    WHERE order_status = 'delivered'
),
rfm_base AS (
    SELECT
        c.customer_unique_id,
        CAST(
            julianday((SELECT snapshot_date FROM snapshot))
            - julianday(MAX(o.order_purchase_timestamp))
            AS INTEGER
        ) AS recency,
        COUNT(DISTINCT o.order_id) AS frequency,
        ROUND(SUM(pay.order_payment), 2) AS monetary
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
    GROUP BY c.customer_unique_id
),
rfm_scored AS (
    SELECT
        customer_unique_id,
        recency,
        frequency,
        monetary,
        NTILE(5) OVER (ORDER BY recency DESC) AS r_score,
        CASE
            WHEN frequency >= 5 THEN 5
            WHEN frequency = 4 THEN 4
            WHEN frequency = 3 THEN 3
            WHEN frequency = 2 THEN 2
            ELSE 1
        END AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM rfm_base
),
segmented AS (
    SELECT
        *,
        CASE
            WHEN r_score >= 4 AND f_score >= 4 THEN 'Чемпионы'
            WHEN r_score >= 3 AND f_score >= 3 THEN 'Лояльные'
            WHEN r_score >= 4 AND f_score <= 2 THEN 'Новые'
            WHEN r_score >= 3 AND f_score <= 2 THEN 'Перспективные'
            WHEN r_score <= 2 AND f_score >= 3 THEN 'В зоне риска'
            WHEN r_score <= 2 AND m_score >= 4 THEN 'Спящие ценные'
            WHEN r_score <= 2 AND f_score <= 2 THEN 'Потерянные'
            ELSE 'Требуют внимания'
        END AS segment
    FROM rfm_scored
)
SELECT
    segment,
    COUNT(*) AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS customers_pct,
    ROUND(SUM(monetary), 2) AS revenue,
    ROUND(100.0 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 2) AS revenue_pct,
    ROUND(AVG(monetary), 2) AS avg_customer_value,
    ROUND(AVG(frequency), 2) AS avg_frequency,
    ROUND(AVG(recency), 1) AS avg_recency_days
FROM segmented
GROUP BY segment
ORDER BY revenue DESC;
