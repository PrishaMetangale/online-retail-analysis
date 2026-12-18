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
