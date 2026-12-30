import csv
from pathlib import Path

with open("logs/load_log.csv", newline="") as file:
    rows = list(csv.DictReader(file))

if len(rows) != 12 or not all(
    r["status"] == "Reconciled"
    and int(r["difference"]) == 0
    and r["checksum_match"] == "True"
    for r in rows
):
    raise ValueError("Reconciliation is incomplete.")

total_original = sum(int(r["original_row_count"]) for r in rows)
total_loaded = sum(int(r["loaded_row_count"]) for r in rows)

report = [
    "# HarvestIQ - Raw Data Loading and Reconciliation",
    "",
    "## 1. Objective",
    "",
    "Load all twelve monthly transaction files as received, "
    "without cleaning, correction or transformation.",
    "",
    "## 2. Loading Results",
    "",
    "| Source File | Original Rows | Loaded Rows | Difference | Checksum Match |",
    "|---|---:|---:|---:|---|"
]

for r in rows:
    report.append(
        f"| {r['source_file']} | "
        f"{r['original_row_count']} | "
        f"{r['loaded_row_count']} | "
        f"{r['difference']} | "
        f"{r['checksum_match']} |"
    )

report.extend([
    f"| **Total** | **{total_original}** | **{total_loaded}** | **0** | **True** |",
    "",
    "## 3. Validation Summary",
    "",
    "- All 12 monthly files loaded into DuckDB.",
    "- Original and loaded row counts match.",
    "- All reconciliation differences are zero.",
    "- SHA-256 checksums match before and after loading.",
    "- No cleaning, corrections or set-asides performed.",
    "",
    "## 4. Supporting Evidence",
    "",
    "- `pipeline/count_rows.py`",
    "- `pipeline/load_raw.py`",
    "- `pipeline/verify_load.py`",
    "- `logs/load_log.csv`",
    "",
    "## 5. Conclusion",
    "",
    "All twelve monthly files have been successfully "
    "loaded and reconciled."
])

Path("load_reconciliation.md").write_text(
    "\n".join(report), encoding="utf-8"
)

print("Reconciliation report generated successfully.")