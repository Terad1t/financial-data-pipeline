CREATE OR REPLACE VIEW v_daily_kpis AS
SELECT
    DATE(t.created_at) AS transaction_date,
    COUNT(*) AS total_transactions,
    ROUND(SUM(t.amount)::numeric, 2) AS total_revenue,
    ROUND(AVG(t.amount)::numeric, 2) AS average_ticket,
    SUM(CASE WHEN t.is_fraud THEN 1 ELSE 0 END) AS fraud_transactions,
    ROUND(
        100.0 * SUM(CASE WHEN t.is_fraud THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0),
        2
    ) AS fraud_rate_percent
FROM transactions t
GROUP BY DATE(t.created_at);