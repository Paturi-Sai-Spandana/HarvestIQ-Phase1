CREATE OR REPLACE TABLE markets AS
SELECT DISTINCT market_clean AS market FROM pattis_measures
WHERE market_clean IS NOT NULL;

CREATE OR REPLACE TABLE sizes AS
SELECT DISTINCT grade_clean AS size FROM pattis_measures;

CREATE OR REPLACE TABLE calendar AS
SELECT DISTINCT txn_day AS day, month(txn_day) AS month, week(txn_day) AS week, year(txn_day) AS year
FROM pattis_measures;

-- clean table without personal details
CREATE OR REPLACE TABLE pattis_safe AS
SELECT * EXCLUDE (PARTY_NAME, MOBILE, VILLAGE) FROM pattis_measures;