import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from clean import audit_and_clean, line_type  # noqa: E402


def raw(rows):
    cols = ["InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID", "Country"]
    return pd.DataFrame(rows, columns=cols)


def test_line_types():
    assert line_type("85123A") == "product"
    assert line_type("22423") == "product"
    assert line_type("POST") == "shipping"
    assert line_type("DOT") == "shipping"
    assert line_type("M") == "fee_or_adjustment"
    assert line_type("AMAZONFEE") == "fee_or_adjustment"
    assert line_type("BANK CHARGES") == "fee_or_adjustment"


def test_duplicates_and_bad_prices_removed():
    r = ["536365", "22423", "CAKESTAND", 2, "12/01/2010 08:26", 12.75, "17850", "United Kingdom"]
    free = ["536366", "22423", "CAKESTAND", 5, "12/01/2010 09:00", 0.0, "17850", "United Kingdom"]
    clean, log = audit_and_clean(raw([r, r, free]))
    assert len(clean) == 1
    assert log.set_index("rule").loc["Exact duplicate rows", "rows"] == 1


def test_cancellation_nets_off_order():
    order = ["581483", "23843", "PAPER CRAFT", 80995, "12/09/2011 09:15", 2.08, "16446", "United Kingdom"]
    cancel = ["C581484", "23843", "PAPER CRAFT", -80995, "12/09/2011 09:27", 2.08, "16446", "United Kingdom"]
    clean, _ = audit_and_clean(raw([order, cancel]))
    assert clean.is_cancel.tolist() == [False, True]
    assert clean.revenue.sum() == 0


def test_partial_last_month_flagged():
    a = ["1", "22423", "X", 1, "11/30/2011 10:00", 1.0, "1", "UK"]
    b = ["2", "22423", "X", 1, "12/09/2011 10:00", 1.0, "1", "UK"]
    clean, _ = audit_and_clean(raw([a, b]))
    assert clean.partial_month.tolist() == [False, True]
