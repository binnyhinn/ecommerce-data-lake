import sqlite3

conn = sqlite3.connect("data/olist.sqlite")
cur = conn.cursor()

tables = cur.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
).fetchall()

for (name,) in tables:
    count = cur.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0]
    print(f"{name}: {count} rows")

conn.close()
