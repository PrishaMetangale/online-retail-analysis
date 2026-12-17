import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from territories import match_cancellations  # noqa: E402


def test_cancellation_matched_to_latest_earlier_sale():
    sales = pd.DataFrame({"invoice_date": pd.to_datetime(["2011-01-05", "2011-02-20", "2011-03-01"]),
                          "customer_id": ["A", "A", "B"], "stock_code": ["X", "X", "X"]})
    cancels = pd.DataFrame({"invoice_date": pd.to_datetime(["2011-03-02", "2011-03-03", "2011-03-04"]),
                            "customer_id": ["A", "B", "C"], "stock_code": ["X", "X", "X"], "revenue": [-10, -5, -1]})
    m = match_cancellations(sales, cancels).set_index("customer_id")
    assert m.loc["A", "sale_date"] == pd.Timestamp("2011-02-20")      # latest earlier sale, not the first
    assert bool(m.loc["A", "later_month"]) is True                       # sold in Feb, cancelled in Mar
    assert bool(m.loc["B", "later_month"]) is False                      # same month
    assert pd.isna(m.loc["C", "sale_date"]) and not m.loc["C", "later_month"]   # no sale to match
