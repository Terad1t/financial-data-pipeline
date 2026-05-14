SELECT
    t.transaction_type,
    COUNT(*) AS total_transactions,
    SUM(CASE WHEN t.is_fraud THEN 1 ELSE 0 END) AS fraud_transactions,
    ROUND(
        100.0 * SUM(CASE WHEN t.is_fraud THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0),
        2
    ) AS fraud_rate_percent,
    ROUND(AVG(t.amount)::numeric, 2) AS average_ticket,
    ROUND(SUM(t.amount)::numeric, 2) AS total_amount
FROM transactions t
GROUP BY t.transaction_type
ORDER BY fraud_rate_percent DESC, total_transactions DESC;