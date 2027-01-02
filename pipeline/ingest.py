import csv
import hashlib
import duckdb
from pathlib import Path
import pandas as pd
from validate import validate

# Project folders
raw_folder = Path("data/raw")
database_folder = Path("database")
logs_folder = Path("logs")

# Find all monthly CSV files
files = sorted(raw_folder.rglob("*.csv"))

if len(files) != 12:
    raise ValueError(f"Expected 12 files, found {len(files)}")

# Connect to DuckDB
db = duckdb.connect("database/harvestiq.duckdb")

results = []

for file in files:
    validate(pd.read_csv(file, dtype=str), file.name)
    # 1. Calculate checksum before loading
    checksum_before = hashlib.sha256(
        file.read_bytes()
    ).hexdigest()

    # 2. Count original rows, excluding header
    with file.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        next(reader, None)
        original_count = sum(1 for row in reader)

    # 3. Create raw table
    table_name = "raw_" + file.stem.lower()

    db.execute(
        f'''
        CREATE OR REPLACE TABLE "{table_name}" AS
        SELECT *
        FROM read_csv(
            ?,
            header = true,
            all_varchar = true,
            nullstr = '__HARVESTIQ_NULL_SENTINEL__'
        )
        ''',
        [str(file)]
    )

    # 4. Count loaded rows
    loaded_count = db.execute(
        f'SELECT COUNT(*) FROM "{table_name}"'
    ).fetchone()[0]

    # 5. Calculate checksum after loading
    checksum_after = hashlib.sha256(
        file.read_bytes()
    ).hexdigest()

    # 6. Reconcile row counts
    set_aside_count = 0
    difference = original_count - loaded_count - set_aside_count
    checksum_match = checksum_before == checksum_after

    if difference == 0 and checksum_match:
        status = "Reconciled"
    else:
        status = "Review required"

    # 7. Record results
    results.append([
        file.name,
        original_count,
        loaded_count,
        set_aside_count,
        difference,
        checksum_before,
        checksum_after,
        checksum_match,
        status
    ])

    print(f"{file.name}")
    print(f"Original rows: {original_count}")
    print(f"Loaded rows: {loaded_count}")
    print(f"Difference: {difference}")
    print(f"Checksum match: {checksum_match}")
    print(f"Status: {status}")
    print("-" * 50)

# 8. Generate load log
with open("logs/load_log.csv", "w", newline="") as f:

    writer = csv.writer(f)

    writer.writerow([
        "source_file",
        "original_row_count",
        "loaded_row_count",
        "set_aside_count",
        "difference",
        "checksum_before",
        "checksum_after",
        "checksum_match",
        "status"
    ])

    writer.writerows(results)

db.close()

print("Raw data loading completed.")
print("Load log saved in logs/load_log.csv")