# Online retail sales review

A year of real orders (Dec 2010 - Dec 2011) from a UK online gift wholesaler. 541,909 invoice lines, 4,300+ customers, 38 countries. Cleaned it, loaded into SQLite, did the questions in SQL + pandas.

[report](reports/report.md) · [territory review](reports/territories.md)

## findings

- very seasonal, Sep-Nov is 38% of the year's sales and November is 2.3x a normal month
- top 10% of customers bring 60% of sales. 63 of the top 20% haven't ordered in 90+ days (£266k over the year), list is in [reports/at_risk_customers.csv](reports/at_risk_customers.csv)
- 73% of new customers reorder at some point but only ~22% order in any given month
- overseas customers spend more each, £3,503 vs £2,101 in the UK

![Monthly sales](reports/charts/1_monthly_sales.png)

Territories (countries as sales territories):
- sales grew 85% from spring to autumn 2011. Germany only grew 44% and Australia shrank
- 5 of the 10 biggest overseas markets get over half their sales from one customer (Netherlands 98%)
- 18% of cancelled value is in a later month than the sale, so a month's number keeps changing after it closes

![Territory growth](reports/charts/4_territory_growth.png)

## data problems

- first best seller list had DOTCOM POSTAGE at #1, plus "Manual" and "POSTAGE". #3 was one 80,995 unit order cancelled 12 min later. Now only product stock codes, with cancellations (C invoices) netted off. 5 of the top 10 changed
- Dec 2011 looked like a 69% crash, but the data stops on 9 Dec. Per trading day Dec was £55k vs £55k in Nov, so the partial month is left out of trends
- Dec 2010 customers looked way more loyal (37% a month vs 22%) becuase the data starts 1 Dec 2010 and every existing customer looks new that month. Only 2011 cohorts are compared
- cancellations don't say which order they reverse. Matched each to the latest earlier sale of the same item to the same customer (95% of value matched), the rest is reported seperately
- 25% of rows have no CustomerID but that's only 15% of sales, so kept in totals and left out of customer analysis
- 5,268 exact duplicate rows and 2,512 lines at £0 or negative price removed. Every rule is in [reports/data_quality.md](reports/data_quality.md)

## run

```bash
pip install -r requirements.txt
python run_all.py
pytest -q
```

Data: Chen, D. (2012). Online Retail. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33. CC BY 4.0. The script downloads a mirror and checks the row count, data isn't committed.
