-- all monthly files, every column as text
CREATE OR REPLACE TABLE raw_pattis AS
SELECT * FROM read_csv('data/raw/**/KHAGS_pattis_*.csv', all_varchar=true, filename=true);