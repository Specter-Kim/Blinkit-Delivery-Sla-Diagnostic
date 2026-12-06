-- (a) Overall compliance under the inclusive <= 10 rule: 79.01%
SELECT ROUND(SUM(within_sla) * 100.0 / COUNT(delivery_minutes), 2)
    AS overall_compliance_pct
FROM orders;

-- Boundary comparison: strict < 10 rule: 57.75%
SELECT ROUND(COUNT(*) * 100.0 / (SELECT COUNT(delivery_minutes) FROM orders), 2)
    AS strict_under_10_pct
FROM orders
WHERE delivery_minutes < 10;

-- (b1) Compliance by city
SELECT ds.city,
       COUNT(o.delivery_minutes) AS delivered_orders,
       ROUND(SUM(o.within_sla) * 100.0 / COUNT(o.delivery_minutes), 2)
           AS compliance_pct
FROM orders AS o
INNER JOIN dark_stores AS ds ON ds.store_id = o.store_id
WHERE o.status = 'Delivered'
GROUP BY ds.city
ORDER BY ds.city;

-- (b2) Compliance by cluster
SELECT ds.cluster,
       COUNT(o.delivery_minutes) AS delivered_orders,
       ROUND(SUM(o.within_sla) * 100.0 / COUNT(o.delivery_minutes), 2)
           AS compliance_pct
FROM orders AS o
INNER JOIN dark_stores AS ds ON ds.store_id = o.store_id
WHERE o.status = 'Delivered'
GROUP BY ds.cluster
ORDER BY compliance_pct ASC;

-- (c) Compliance by hour band
SELECT h.band,
       COUNT(o.delivery_minutes) AS delivered_orders,
       ROUND(SUM(o.within_sla) * 100.0 / COUNT(o.delivery_minutes), 2)
           AS compliance_pct
FROM orders AS o
INNER JOIN hour_bands AS h
    ON STRFTIME('%H', o.order_ts) = h.hour_text
WHERE o.status = 'Delivered'
GROUP BY h.band
ORDER BY compliance_pct ASC;

-- (d) Compliance by category, retaining categories with > 1000 delivered orders
SELECT o.category,
       COUNT(o.delivery_minutes) AS delivered_orders,
       ROUND(SUM(o.within_sla) * 100.0 / COUNT(o.delivery_minutes), 2)
           AS compliance_pct
FROM orders AS o
WHERE o.status = 'Delivered'
GROUP BY o.category
HAVING COUNT(o.delivery_minutes) > 1000
ORDER BY compliance_pct ASC;

-- (e) LEFT JOIN count for every store, including the inactive Powai Annex (0)
SELECT ds.store_id, ds.store_name, COUNT(o.order_id) AS orders_handled
FROM dark_stores AS ds
LEFT JOIN orders AS o ON o.store_id = ds.store_id
GROUP BY ds.store_id, ds.store_name
ORDER BY orders_handled ASC, ds.store_id ASC;
