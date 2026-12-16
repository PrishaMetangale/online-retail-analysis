"""Load the clean data into SQLite (data/retail.db) as table `lines`.

    python src/load_db.py
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "retail.db"


def main() -> None:
    df = pd.read_csv(ROOT / "data" / "clean" / "online_retail_clean.csv",
                     dtype={"customer_id": str, "invoice_no": str, "stock_code": str})
    for c in ("is_cancel", "partial_month"):
        df[c] = df[c].astype(int)
    DB.unlink(missing_ok=True)
    with sqlite3.connect(DB) as con:
        df.to_sql("lines", con, index=False)
        con.execute("create index ix_date on lines (invoice_date)")
        con.execute("create index ix_cust on lines (customer_id)")
    print(f"Loaded {len(df):,} rows into {DB.name}")


if __name__ == "__main__":
    main()
