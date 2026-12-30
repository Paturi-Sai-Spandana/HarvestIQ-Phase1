import csv
from pathlib import Path

raw_folder = Path("data/raw")

for file in sorted(raw_folder.glob("*.csv")):

    with file.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        next(reader, None)

        count = sum(1 for row in reader)

    print(f"{file.name}: {count} rows")