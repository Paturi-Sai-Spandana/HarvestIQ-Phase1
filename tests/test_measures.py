import duckdb
import pytest

@pytest.mark.parametrize("txn, pay, expected", [
    ("13-08-2026", "2026-08-20", 7),     # two different formats
    ("13/08/26", None, None),            # not paid yet
    ("2026-08-13", "10-08-2026", -3),    # paid before dispatch
])
def test_payment_delay(txn, pay, expected):
    con = duckdb.connect()
    con.execute("CREATE TABLE pattis_named (TXN_DATE VARCHAR, PAY_DATE VARCHAR)")
    con.execute("INSERT INTO pattis_named VALUES (?, ?)", [txn, pay])
    con.execute(open("sql/04_measures.sql").read())
    assert con.execute("SELECT pay_delay_days FROM pattis_measures").fetchone()[0] == expected