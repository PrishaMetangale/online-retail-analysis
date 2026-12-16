"""Audit and clean the Online Retail data. Every rule is logged with how many
rows and how much revenue it touches.

Rules
  1. exact duplicate rows                      -> removed
  2. zero or negative unit price               -> removed (stock write-offs, bad-debt adjustments)
  3. non-product lines (postage, Amazon fees,  -> kept, but tagged so product
     bank charges, manual adjustments...)         analysis can leave them out
  4. cancellations (invoice no. starting "C")  -> kept as negative lines, so they
                                                  net off against the original order
  5. missing CustomerID                         -> kept for revenue, left out of customer analysis
  6. the last month stops on 9 Dec 2011        -> flagged; monthly views use Dec 2010 - Nov 2011

    python src/clean.py   -> data/clean/online_retail_clean.csv, reports/data_quality.md
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "online_retail.csv"
CLEAN = ROOT / "data" / "clean" / "online_retail_clean.csv"
REPORTS = ROOT / "reports"

SHIPPING = {"POST", "DOT", "C2"}


def line_type(code: str) -> str:
    if code in SHIPPING:
        return "shipping"
    if code[:5].isdigit():
        return "product"
    return "fee_or_adjustment"   # AMAZONFEE, BANK CHARGES, M (manual), D (discount), CRUK, S (samples)...


def audit_and_clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = raw.rename(columns={"InvoiceNo": "invoice_no", "StockCode": "stock_code", "Description": "description",
                             "Quantity": "qty", "InvoiceDate": "invoice_date", "UnitPrice": "unit_price",
                             "CustomerID": "customer_id", "Country": "country"}).copy()
    df["invoice_date"] = pd.to_datetime(df.invoice_date, format="%m/%d/%Y %H:%M")
    df["revenue"] = df.qty * df.unit_price
    log = []

    def add(rule, mask, action):
        log.append(dict(rule=rule, rows=int(mask.sum()), revenue=float(df.loc[mask, "revenue"].sum()), action=action))

    dup = df.duplicated()
    add("Exact duplicate rows", dup, "removed")
    df = df[~dup]

    bad_price = df.unit_price <= 0
    add("Unit price zero or negative", bad_price, "removed: write-offs and bad-debt adjustments, not sales")
    df = df[~bad_price].copy()

    df["line_type"] = df.stock_code.astype(str).map(line_type)
    add("Postage and carriage lines", df.line_type == "shipping", "kept, tagged 'shipping'")
    add("Fees and manual adjustments", df.line_type == "fee_or_adjustment",
        "kept, tagged: Amazon fees, bank charges, manual entries, discounts")

    df["is_cancel"] = df.invoice_no.astype(str).str.startswith("C")
    add("Cancellation lines", df.is_cancel, "kept as negative quantities, so they net off the original order")

    no_cust = df.customer_id.isna()
    add("Missing CustomerID", no_cust, "kept for revenue; left out of customer analysis")

    last_day = df.invoice_date.max()
    partial = df.invoice_date >= last_day.to_period("M").start_time
    add(f"Partial last month (data ends {last_day:%d %b %Y})", partial, "left out of monthly trends")
    df["partial_month"] = partial
    return df, pd.DataFrame(log)


def main() -> None:
    raw = pd.read_csv(RAW, dtype={"CustomerID": str, "InvoiceNo": str, "StockCode": str})
    clean, log = audit_and_clean(raw)
    CLEAN.parent.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(exist_ok=True)
    clean.to_csv(CLEAN, index=False)

    gross = (raw.Quantity * raw.UnitPrice).sum()
    lines = ["# Data quality log\n",
             f"Raw: {len(raw):,} rows, £{gross:,.0f} if every line is summed as it stands. "
             f"Clean: {len(clean):,} rows.\n",
             "| Rule | Rows | Revenue on those rows (£) | Action |", "| --- | --- | --- | --- |"]
    lines += [f"| {r.rule} | {r.rows:,} | {r.revenue:,.0f} | {r.action} |" for r in log.itertuples()]
    (REPORTS / "data_quality.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines[1:2] + lines[4:]))


if __name__ == "__main__":
    main()
