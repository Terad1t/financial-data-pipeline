CREATE OR REPLACE VIEW v_transaction_enriched AS
SELECT
    t.id AS transaction_id,
    t.created_at,
    t.amount,
    t.transaction_type,
    t.is_fraud,
    u.id AS user_id,
    u.name AS user_name,
    u.email AS user_email,
    u.country AS user_country,
    m.id AS merchant_id,
    m.name AS merchant_name,
    m.category AS merchant_category,
    m.country AS merchant_country,
    d.id AS device_id,
    d.device_type,
    d.os,
    d.ip_address
FROM transactions t
JOIN users u ON u.id = t.user_id
JOIN merchants m ON m.id = t.merchant_id
JOIN devices d ON d.id = t.device_id;