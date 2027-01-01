-- real dates from the mixed formats
CREATE OR REPLACE TABLE pattis_dated AS
SELECT *,
  try_strptime(TXN_DATE, ['%d-%m-%Y','%Y-%m-%d','%d/%m/%y','%d-%b-%y'])::DATE AS txn_day,
  try_strptime(PAY_DATE, ['%d-%m-%Y','%Y-%m-%d','%d/%m/%y','%d-%b-%y'])::DATE AS pay_day
FROM pattis_named;

-- payment delay in days, defined only here (blank if no pay date)
CREATE OR REPLACE TABLE pattis_measures AS
SELECT *, date_diff('day', txn_day, pay_day) AS pay_delay_days
FROM pattis_dated;