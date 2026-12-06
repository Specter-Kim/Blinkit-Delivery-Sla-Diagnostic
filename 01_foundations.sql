-- (a) WHERE: stores in Mumbai
SELECT store_id, store_name, city, cluster
FROM dark_stores
WHERE city = 'Mumbai'
ORDER BY store_id;

-- (b) DISTINCT: the list of clusters
SELECT DISTINCT cluster
FROM dark_stores
ORDER BY cluster;

-- (c) LIKE with %: stores whose name starts with Powai (3 rows)
SELECT store_id, store_name
FROM dark_stores
WHERE store_name LIKE 'Powai%';

-- (d) ORDER BY + LIMIT: five slowest delivered orders (then order_id ascending)
SELECT order_id, delivery_minutes
FROM orders
WHERE status = 'Delivered'
ORDER BY delivery_minutes DESC, order_id ASC
LIMIT 5;

-- (e) BETWEEN: delivered orders from 11 through 15 minutes inclusive (1079 rows)
SELECT order_id, delivery_minutes
FROM orders
WHERE status = 'Delivered'
  AND delivery_minutes BETWEEN 11 AND 15;

-- (f) IS NULL: orders with no delivery time (384 rows)
SELECT order_id, status, delivery_minutes
FROM orders
WHERE delivery_minutes IS NULL;

-- (g) Temporary aliased column: minutes over the SLA among delivered orders
SELECT order_id, delivery_minutes, delivery_minutes - 10 AS minutes_over_sla
FROM orders
WHERE status = 'Delivered';
