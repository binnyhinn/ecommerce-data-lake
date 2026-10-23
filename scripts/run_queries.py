import duckdb
from pathlib import Path

con = duckdb.connect()
con.execute("""
CREATE VIEW fact_orders AS
SELECT * FROM read_parquet('curated/fact_orders/**/*.parquet', hive_partitioning=true)
""")

queries = {
    "q1_monthly_revenue": """
SELECT order_year, order_month,
       COUNT(*) AS orders,
       ROUND(SUM(total_paid), 2) AS revenue
FROM fact_orders
WHERE order_status = 'delivered'
GROUP BY order_year, order_month
ORDER BY order_year, order_month
""",
    "q2_top_states_by_revenue": """
SELECT customer_state,
       COUNT(*) AS orders,
       ROUND(SUM(total_paid), 2) AS revenue
FROM fact_orders
WHERE order_status = 'delivered'
GROUP BY customer_state
ORDER BY revenue DESC
LIMIT 10
""",
    "q3_late_delivery_by_state": """
SELECT customer_state,
       COUNT(*) AS delivered_orders,
       ROUND(100.0 * SUM(is_late) / COUNT(*), 2) AS late_pct,
       ROUND(AVG(delivery_days), 1) AS avg_delivery_days
FROM fact_orders
WHERE order_status = 'delivered' AND delivered_ts IS NOT NULL
GROUP BY customer_state
HAVING COUNT(*) >= 100
ORDER BY late_pct DESC
""",
    "q4_payment_type_share": """
SELECT main_payment_type,
       COUNT(*) AS orders,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_orders
FROM fact_orders
WHERE main_payment_type IS NOT NULL
GROUP BY main_payment_type
ORDER BY orders DESC
""",
}

Path("queries/results").mkdir(parents=True, exist_ok=True)

for name, sql in queries.items():
    Path(f"queries/{name}.sql").write_text(sql.strip() + ";\n")
    df = con.execute(sql).df()
    df.to_csv(f"queries/results/{name}.csv", index=False)
    print(f"\n=== {name} ===")
    print(df.to_string(index=False))