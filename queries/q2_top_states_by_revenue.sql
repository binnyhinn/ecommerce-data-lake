SELECT customer_state,
       COUNT(*) AS orders,
       ROUND(SUM(total_paid), 2) AS revenue
FROM fact_orders
WHERE order_status = 'delivered'
GROUP BY customer_state
ORDER BY revenue DESC
LIMIT 10;
