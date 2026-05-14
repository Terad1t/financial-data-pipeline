SELECT
    m.id AS merchant_id,
    m.name AS merchant_name,
    m.category,
    m.country,
    COUNT(t.id) AS total_transactions,
    ROUND(SUM(t.amount)::numeric, 2) AS total_revenue,
    ROUND(AVG(t.amount)::numeric, 2) AS average_ticket
FROM transactions t
JOIN merchants m ON m.id = t.merchant_id
GROUP BY m.id, m.name, m.category, m.country
ORDER BY total_revenue DESC, total_transactions DESC;