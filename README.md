# E-Commerce Data Lake (Raw → Cleaned → Curated)

A small data lake pipeline built on the Olist Brazilian e-commerce dataset (~100K orders). It ingests raw data, cleans it into Parquet, builds a partitioned analytics table, and answers business questions with SQL.

**Stack:** Python, DuckDB, SQL, Parquet (pandas, pyarrow)

> Built and run locally with DuckDB. The layout and SQL are designed to map directly onto AWS (S3, Glue, Athena). See "AWS mapping" below. I have not run this on AWS yet.

## Architecture

```
olist.sqlite
    |  scripts/export_raw.py
    v
raw/        CSV files, one folder per table
    |  scripts/clean_data.py
    v
cleaned/    Parquet: deduplicated, trimmed text, empty strings -> NULL, typed timestamps
    |  scripts/build_curated.py
    v
curated/    fact_orders: one row per order, partitioned by order_year / order_month
    |  scripts/run_queries.py
    v
queries/    SQL files + result CSVs
```

Target AWS architecture (planned):

![AWS architecture](docs/aws-target-architecture.png)

## AWS mapping

| This project (local) | AWS equivalent |
|---|---|
| `raw/`, `cleaned/`, `curated/` folders | S3 prefixes in one bucket |
| DuckDB cleaning + join scripts | AWS Glue job (PySpark) |
| Hive-style partition folders (`order_year=2018/order_month=10/`) | Same layout, registered in the Glue Data Catalog |
| DuckDB SQL in `queries/*.sql` | Amazon Athena queries |

## What the pipeline does

1. **Raw:** exports 4 tables (customers, orders, order_items, payments) to CSV.
2. **Cleaned:** removes duplicate rows, trims text, converts empty strings to NULL, casts date columns to timestamps, saves as Parquet.
3. **Curated:** pre-aggregates items and payments per order (to avoid join duplication), joins with orders and customers, adds `delivery_days` and `is_late`, writes Parquet partitioned by year and month.
4. **Analytics:** 4 SQL queries on the curated table.

## Results

| Layer | Size |
|---|---|
| Raw CSV | 44.8 MB |
| Cleaned Parquet | 27.6 MB (38% smaller) |
| Curated Parquet | 9.5 MB (one row per order) |

Rows: 99,441 orders.

**Findings from the queries**
- Late deliveries vary a lot by state: Alagoas (AL) has the highest late rate at about 24%, Maranhão (MA) about 20%, while São Paulo (SP) is about 6%.
- Credit card is the main payment type for about 75% of orders, boleto about 20%.

Full results are in `queries/results/`.

## Screenshots

**Cleaning: CSV vs Parquet size**

![Cleaning output](docs/clean-output.png)

**Curated layer: partitioned by year and month**

![Curated partitions](docs/curated-partitions.png)

**SQL query results**

![Query results](docs/query-results.png)

## Project structure

```
scripts/     export_raw.py, clean_data.py, build_curated.py, run_queries.py, compare_sizes.py
queries/     SQL files and results/
docs/        screenshots and architecture diagram
requirements.txt
```

## How to run

1. Download the Olist dataset from Kaggle and place `olist.sqlite` in `data/`.

2. Set up the environment:

```
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
```

3. Run in order:

```
   python scripts/export_raw.py
   python scripts/clean_data.py
   python scripts/build_curated.py
   python scripts/run_queries.py
   python scripts/compare_sizes.py
```

## Next steps

- Run the same pipeline on AWS (S3 + Glue + Athena) and compare scan cost on CSV vs Parquet.
- Add data quality checks and tests.

## Author

R. Binny Hinn: [GitHub](https://github.com/binnyhinn) | [LinkedIn](https://www.linkedin.com/in/binny-hinn-4303873ba)