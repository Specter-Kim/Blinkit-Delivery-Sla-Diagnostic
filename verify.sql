-- Exact deterministic-data checkpoints (SQLite 3.25+).
-- Result: dark_stores = 13
SELECT COUNT(*) AS dark_store_rows FROM dark_stores;

-- Result: hour_bands = 17
SELECT COUNT(*) AS hour_band_rows FROM hour_bands;

-- Result: orders = 6000
SELECT COUNT(*) AS order_rows FROM orders;

-- Result: Delivered = 5616; Cancelled = 384
SELECT status, COUNT(*) AS order_count
FROM orders
GROUP BY status
ORDER BY status;
