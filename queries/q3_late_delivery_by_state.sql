SELECT customer_state,
       COUNT(*) AS delivered_orders,
       ROUND(100.0 * SUM(is_late) / COUNT(*), 2) AS late_pct,
       ROUND(AVG(delivery_days), 1) AS avg_delivery_days
FROM fact_orders
WHERE order_status = 'delivered' AND delivered_ts IS NOT NULL
GROUP BY customer_state
HAVING COUNT(*) >= 100
ORDER BY late_pct DESC;
