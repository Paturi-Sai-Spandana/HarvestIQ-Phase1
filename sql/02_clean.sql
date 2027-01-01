-- exact duplicates and test rows removed
CREATE OR REPLACE TABLE pattis AS
SELECT DISTINCT * EXCLUDE (filename)
FROM raw_pattis
WHERE NOT regexp_matches(lower(coalesce(PARTY_NAME, '')), 'test|dummy|sample|trial');