import csv

with open("logs/load_log.csv", newline="") as file:
    rows = list(csv.DictReader(file))

total_original = sum(int(r["original_row_count"]) for r in rows)
total_loaded = sum(int(r["loaded_row_count"]) for r in rows)

print("Total files:", len(rows))
print("Total original rows:", total_original)
print("Total loaded rows:", total_loaded)
print("Total difference:", total_original - total_loaded)

print("All row counts match:",
      all(int(r["difference"]) == 0 for r in rows))

print("All checksums match:",
      all(r["checksum_match"] == "True" for r in rows))

print("All files reconciled:",
      len(rows) == 12 and
      all(r["status"] == "Reconciled" for r in rows))