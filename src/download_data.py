"""Download the Online Retail dataset (UCI Machine Learning Repository).

Source: Chen, D. (2012). Online Retail [Dataset]. UCI Machine Learning Repository.
https://doi.org/10.24432/C5BW33 - licensed CC BY 4.0.

The UCI file is an .xlsx; this script fetches a CSV copy of the same 541,909 rows
published in the Spark: The Definitive Guide repository (databricks/Spark-The-Definitive-Guide).

    python src/download_data.py   -> data/raw/online_retail.csv
"""
from pathlib import Path
from urllib.request import urlretrieve

URL = ("https://raw.githubusercontent.com/databricks/Spark-The-Definitive-Guide/"
       "master/data/retail-data/all/online-retail-dataset.csv")
OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "online_retail.csv"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    if not OUT.exists():
        print(f"Downloading {URL}")
        urlretrieve(URL, OUT)
    with open(OUT) as f:
        rows = sum(1 for _ in f) - 1
    print(f"{OUT.name}: {rows:,} rows")
    assert rows == 541_909, "unexpected row count: is this the right file?"


if __name__ == "__main__":
    main()
