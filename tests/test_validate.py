import pandas as pd
import pytest
from pipeline.validate import RULES

BAD = {
    "UNIT": "Bags", "QTY": "0", "RATE": "abc", "AMOUNT": "-5",
    "TXN_DATE": "01-01-2020", "PAY_DATE": "soon", "TYPE": "Refund",
    "VARIETY": "Mango", "GRADE": "Huge", "MARKET": "Pune",
    "TXN_NO": None, "PARTY_CODE": None, "PARTY_NAME": None,
    "MOBILE": "123", "VILLAGE": " ", "REMARKS": "unknown",
    "FREIGHT": "free", "COMMISSION": "50%",
}

@pytest.mark.parametrize("col", list(RULES))
def test_rule_rejects_bad_value(col):
    assert not RULES[col](pd.Series([BAD[col]], dtype="str")).iloc[0]