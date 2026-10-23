SELECT order_year, order_month,
       COUNT(*) AS orders,
       ROUND(SUM(total_paid), 2) AS revenue
FROM fact_orders
WHERE order_status = 'delivered'
GROUP BY order_year, order_month
ORDER BY order_year, order_month;
