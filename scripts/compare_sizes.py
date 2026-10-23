from pathlib import Path


def size_mb(folder, pattern):
    total = sum(p.stat().st_size for p in Path(folder).rglob(pattern))
    return total / 1_048_576


raw = size_mb("raw", "*.csv")
cleaned = size_mb("cleaned", "*.parquet")
curated = size_mb("curated", "*.parquet")

print(f"raw CSV:           {raw:.1f} MB")
print(f"cleaned Parquet:   {cleaned:.1f} MB")
print(f"curated Parquet:   {curated:.1f} MB")
print(f"cleaned is {100 * (1 - cleaned / raw):.0f}% smaller than raw")