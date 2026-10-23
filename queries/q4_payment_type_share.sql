SELECT main_payment_type,
       COUNT(*) AS orders,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_orders
FROM fact_orders
WHERE main_payment_type IS NOT NULL
GROUP BY main_payment_type
ORDER BY orders DESC;
