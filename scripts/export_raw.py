import sqlite3
import pandas as pd
from pathlib import Path

conn = sqlite3.connect("data/olist.sqlite")

all_tables = [r[0] for r in conn.execute(
    "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
)]
print("Tables found:", all_tables)

# table in sqlite -> folder name in raw/
wanted = {
    "customers": "customers",
    "orders": "orders",
    "order_items": "order_items",
    "order_payments": "payments",
}

for table, folder in wanted.items():
    if table not in all_tables:
        print(f"MISSING: {table}")
        continue
    out_dir = Path("raw") / folder
    out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_sql(f'SELECT * FROM "{table}"', conn)
    df.to_csv(out_dir / f"{table}.csv", index=False)
    print(f"{table}: {len(df)} rows -> raw/{folder}/{table}.csv")

conn.close()
