import duckdb
from pathlib import Path

con = duckdb.connect()

con.execute("""
COPY (
    WITH items AS (
        SELECT order_id,
               COUNT(*)           AS items_count,
               SUM(price)         AS items_revenue,
               SUM(freight_value) AS freight_total
        FROM read_parquet('cleaned/order_items/*.parquet')
        GROUP BY order_id
    ),
    pays AS (
        SELECT order_id,
               SUM(payment_value)                    AS total_paid,
               arg_max(payment_type, payment_value)  AS main_payment_type
        FROM read_parquet('cleaned/payments/*.parquet')
        GROUP BY order_id
    )
    SELECT
        o.order_id,
        c.customer_unique_id,
        c.customer_city,
        c.customer_state,
        o.order_status,
        o.order_purchase_timestamp                         AS purchase_ts,
        o.order_delivered_customer_date                    AS delivered_ts,
        o.order_estimated_delivery_date                    AS estimated_delivery_ts,
        i.items_count,
        i.items_revenue,
        i.freight_total,
        p.total_paid,
        p.main_payment_type,
        date_diff('day', o.order_purchase_timestamp,
                  o.order_delivered_customer_date)         AS delivery_days,
        CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
             THEN 1 ELSE 0 END                             AS is_late,
        year(o.order_purchase_timestamp)                   AS order_year,
        month(o.order_purchase_timestamp)                  AS order_month
    FROM read_parquet('cleaned/orders/*.parquet') o
    LEFT JOIN read_parquet('cleaned/customers/*.parquet') c USING (customer_id)
    LEFT JOIN items i USING (order_id)
    LEFT JOIN pays  p USING (order_id)
    WHERE o.order_purchase_timestamp IS NOT NULL
) TO 'curated/fact_orders'
  (FORMAT PARQUET, PARTITION_BY (order_year, order_month), OVERWRITE_OR_IGNORE true)
""")

n = con.execute(
    "SELECT COUNT(*) FROM read_parquet('curated/fact_orders/**/*.parquet', hive_partitioning=true)"
).fetchone()[0]
print("curated fact_orders rows:", n)

files = list(Path("curated/fact_orders").rglob("*.parquet"))
print("partition files:", len(files))