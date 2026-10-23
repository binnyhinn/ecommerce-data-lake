import duckdb
from pathlib import Path

con = duckdb.connect()

# folder in raw/ -> file name
tables = {
    "customers": "customers",
    "orders": "orders",
    "order_items": "order_items",
    "payments": "order_payments",
}

for folder, name in tables.items():
    src = Path("raw") / folder / f"{name}.csv"
    if not src.exists():
        print(f"MISSING: {src}")
        continue

    s = src.as_posix()
    cols = con.execute(
        f"DESCRIBE SELECT * FROM read_csv_auto('{s}', header=true)"
    ).fetchall()

    exprs = []
    for col, ctype, *_ in cols:
        q = f'"{col}"'
        if any(k in col for k in ("date", "timestamp", "_at")):
            exprs.append(f"TRY_CAST({q} AS TIMESTAMP) AS {q}")
        elif ctype == "VARCHAR":
            exprs.append(f"NULLIF(TRIM({q}), '') AS {q}")
        else:
            exprs.append(q)

    out_dir = Path("cleaned") / folder
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{name}.parquet"
    o = out.as_posix()

    con.execute(
        f"COPY (SELECT DISTINCT {', '.join(exprs)} "
        f"FROM read_csv_auto('{s}', header=true)) "
        f"TO '{o}' (FORMAT PARQUET)"
    )

    before = con.execute(f"SELECT COUNT(*) FROM read_csv_auto('{s}')").fetchone()[0]
    after = con.execute(f"SELECT COUNT(*) FROM read_parquet('{o}')").fetchone()[0]
    csv_mb = src.stat().st_size / 1_048_576
    pq_mb = out.stat().st_size / 1_048_576
    print(f"{name}: {before} -> {after} rows | CSV {csv_mb:.1f} MB -> Parquet {pq_mb:.1f} MB")
