-- (a) Daily compliance for all 28 dates
SELECT
    order_date,
    COUNT(delivery_minutes) AS delivered_orders,
    ROUND(SUM(within_sla) * 100.0 / COUNT(delivery_minutes), 2)
        AS compliance_pct
FROM orders
WHERE status = 'Delivered'
GROUP BY order_date
ORDER BY order_date;

-- (b1) First seven days
SELECT ROUND(SUM(within_sla) * 100.0 / COUNT(delivery_minutes), 2)
    AS first_7_days_pct
FROM orders
WHERE status = 'Delivered'
  AND order_date BETWEEN '2026-10-05' AND '2026-10-11';

-- (b2) Last seven days
SELECT ROUND(SUM(within_sla) * 100.0 / COUNT(delivery_minutes), 2)
    AS last_7_days_pct
FROM orders
WHERE status = 'Delivered'
  AND order_date BETWEEN '2026-10-26' AND '2026-11-01';
