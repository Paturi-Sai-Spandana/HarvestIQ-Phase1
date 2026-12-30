# HarvestIQ - Raw Data Loading and Reconciliation

## 1. Objective

Load all twelve monthly transaction files as received, without cleaning, correction or transformation.

## 2. Loading Results

| Source File | Original Rows | Loaded Rows | Difference | Checksum Match |
|---|---:|---:|---:|---|
| KHAGS_pattis_2025_12.csv | 17 | 17 | 0 | True |
| KHAGS_pattis_2026_01.csv | 12 | 12 | 0 | True |
| KHAGS_pattis_2026_02.csv | 12 | 12 | 0 | True |
| KHAGS_pattis_2026_03.csv | 10 | 10 | 0 | True |
| KHAGS_pattis_2026_04.csv | 12 | 12 | 0 | True |
| KHAGS_pattis_2026_05.csv | 8 | 8 | 0 | True |
| KHAGS_pattis_2026_06.csv | 41 | 41 | 0 | True |
| KHAGS_pattis_2026_07.csv | 392 | 392 | 0 | True |
| KHAGS_pattis_2026_08.csv | 413 | 413 | 0 | True |
| KHAGS_pattis_2026_09.csv | 378 | 378 | 0 | True |
| KHAGS_pattis_2026_10.csv | 206 | 206 | 0 | True |
| KHAGS_pattis_2026_11.csv | 54 | 54 | 0 | True |
| **Total** | **1555** | **1555** | **0** | **True** |

## 3. Validation Summary

- All 12 monthly files loaded into DuckDB.
- Original and loaded row counts match.
- All reconciliation differences are zero.
- SHA-256 checksums match before and after loading.
- No cleaning, corrections or set-asides performed.

## 4. Supporting Evidence

- `pipeline/count_rows.py`
- `pipeline/load_raw.py`
- `pipeline/verify_load.py`
- `logs/load_log.csv`

## 5. Conclusion

All twelve monthly files have been successfully loaded and reconciled.