# Online Retail: sales review on real transaction data

One year of real orders (Dec 2010 - Dec 2011) from a UK online gift wholesaler: 541,909 invoice lines,
4,300+ customers, 38 countries. I cleaned it, loaded it into SQLite, answered business questions in SQL
and pandas, and wrote up what the company should do. **[Read the report →](reports/report.md)**

## What I found

- **Seasonal:** Sep-Nov bring in 38% of the year's sales; November is 2.3x a normal month.
- **A few customers carry the business:** the top 10% of customers bring 60% of sales. 63 of the top 20%
  have not ordered in 90+ days (£266k spent over the year): [call list](reports/at_risk_customers.csv).
- **New customers come back, but not often:** 73% reorder at some point, but only about 22% order in any given month.
- **Overseas buyers spend more each:** £3,503 per customer against £2,101 in the UK.

![Monthly sales](reports/charts/1_monthly_sales.png)

## Territory review

Countries as sales territories: who kept up with the season, which markets depend on one customer, and how often a
sale is reversed after the month closes. **[Read it →](reports/territories.md)**

- The company grew 85% from spring to autumn 2011; Germany grew 44% and Australia shrank, so both fell behind.
- 5 of the 10 biggest overseas markets get over half their sales from a single customer (Netherlands: 98%).
- 18% of cancelled value lands in a later month than the sale, so a month's sales figure keeps changing after it closes.

![Territory growth](reports/charts/4_territory_growth.png)

## What broke, and how I fixed it

| Problem | What broke | Fix |
| --- | --- | --- |
| Best-seller list | My first top-10 had **DOTCOM POSTAGE at #1**, plus "Manual" and "POSTAGE". #3 was a single 80,995-unit order cancelled 12 minutes later | Kept product stock codes only and netted cancellation lines (`C` invoices) against orders. 5 of the 10 changed |
| December 2011 | Monthly chart showed a **69% crash** in the last month | The data stops on 9 Dec. Per trading day, Dec was £55k vs £55k in Nov. Partial month left out of trends |
| Cohort retention | Dec 2010 customers looked far more loyal (37% a month vs 22%) | The data starts 1 Dec 2010, so every existing customer looks "new" that month. Compared only true 2011 cohorts |
| Linking cancellations to sales | Cancellation invoices don't say which order they reverse | Matched each to the latest earlier sale of the same item to the same customer (95% of value matched); the rest is reported separately, not guessed |
| Missing customers | 25% of rows have no CustomerID | It is only 15% of sales: kept in sales totals, left out of customer analysis, and said so in the report |
| Duplicates and junk | 5,268 exact duplicate rows; 2,512 lines at £0 or negative price (write-offs) | Removed, with every rule logged: [data_quality.md](reports/data_quality.md) |

## Run it

```bash
pip install -r requirements.txt
python run_all.py        # downloads the data, cleans, loads SQLite, writes reports/
pytest -q
```

```
src/download_data.py   fetch the CSV and check the row count
src/clean.py           cleaning rules + data quality log
src/load_db.py         load into data/retail.db (SQLite)
sql/                   the queries (01 monthly ... 06 customer spend)
src/analysis.py        cohorts, concentration, charts, report.md
src/territories.py     territory review: seasonal growth, one-customer markets, late cancellations
tests/                 tests for the cleaning rules
```

## Data

Chen, D. (2012). *Online Retail* [Dataset]. UCI Machine Learning Repository.
https://doi.org/10.24432/C5BW33. Licensed under CC BY 4.0. The script downloads a mirror of the same file
(541,909 rows, checked on download). The data is not committed to this repo.
