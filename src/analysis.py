"""Run the SQL, work out cohorts and customer value in pandas, draw charts,
write reports/report.md. Every number in the report is computed here.

    python src/analysis.py
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DB, SQL, REPORTS = ROOT / "data" / "retail.db", ROOT / "sql", ROOT / "reports"
CHARTS = REPORTS / "charts"
DATA_END = pd.Timestamp("2011-12-09 23:59")

BLUE, ORANGE, GREY = "#257de0", "#f47230", "#9c9c9c"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2, "xtick.color": TEXT2,
    "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "savefig.dpi": 200, "savefig.bbox": "tight",
})


def q(con, name):
    return pd.read_sql((SQL / f"{name}.sql").read_text(), con)


def label_end(ax, x, y, text, color, dy=0):
    ax.plot([x], [y], "o", color=color, ms=4)
    ax.annotate(text, (x, y), xytext=(6, dy), textcoords="offset points", va="center", fontsize=9, color=TEXT)


def main() -> None:
    CHARTS.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    f = {}

    # ---------------- 1. monthly trend
    m = q(con, "01_monthly")
    f["year_revenue"] = m.net_revenue.sum()
    f["nov"] = m.net_revenue[m.month == "2011-11"].iloc[0]
    f["sep_nov_share"] = m.net_revenue[m.month >= "2011-09"].sum() / f["year_revenue"]
    f["jan_aug_avg"] = m.net_revenue[(m.month >= "2011-01") & (m.month <= "2011-08")].mean()
    f["nov_vs_avg"] = f["nov"] / f["jan_aug_avg"]
    f["nov_vs_dec10"] = f["nov"] / m.net_revenue[m.month == "2010-12"].iloc[0] - 1

    dec = pd.read_sql("""select substr(invoice_date,1,10) as day, sum(revenue) as rev from lines
                         where line_type='product' and invoice_date >= '2011-11-01' group by day""", con)
    dec["day"] = pd.to_datetime(dec.day)
    f["dec11_total"] = dec.rev[dec.day >= "2011-12-01"].sum()
    f["dec11_naive_drop"] = f["dec11_total"] / f["nov"] - 1
    f["dec11_per_day"] = dec.rev[dec.day >= "2011-12-01"].mean()
    f["nov_per_day"] = dec.rev[dec.day < "2011-12-01"].mean()
    f["trading_days_dec"] = int((dec.day >= "2011-12-01").sum())

    fig, ax = plt.subplots(figsize=(8, 3.6))
    x = range(len(m))
    ax.bar(x, m.net_revenue, color=[ORANGE if mm >= "2011-09" else BLUE for mm in m.month], width=0.7)
    ax.set_xticks(list(x), [pd.Period(mm).strftime("%b\n%Y") if mm in ("2010-12", "2011-01") else
                            pd.Period(mm).strftime("%b") for mm in m.month])
    ax.yaxis.set_major_formatter(lambda v, _: f"£{v / 1e3:,.0f}k")
    ax.set_ylabel("Net product sales")
    ax.set_title(f"Sep-Nov bring in {f['sep_nov_share']:.0%} of the year's sales; November alone is "
                 f"{f['nov_vs_avg']:.1f}x a typical month")
    ax.text(-0.4, ax.get_ylim()[1] * 0.97, "Dec 2011 not shown: data stops on 9 Dec",
            ha="left", va="top", fontsize=8.5, color=TEXT2)
    fig.savefig(CHARTS / "1_monthly_sales.png")
    plt.close(fig)

    # ---------------- 2. cohorts: do new customers come back?
    orders = q(con, "05_customer_orders")
    orders["order_time"] = pd.to_datetime(orders.order_time)
    orders["month"] = orders.order_time.dt.to_period("M")
    first = orders.groupby("customer_id").month.min().rename("cohort")
    orders = orders.join(first, on="customer_id")
    orders["k"] = (orders.month - orders.cohort).apply(lambda d: d.n)
    size = orders.groupby("cohort").customer_id.nunique()
    active = orders.groupby(["cohort", "k"]).customer_id.nunique().unstack(fill_value=0)
    ret = active.div(size, axis=0)

    dec10 = ret.loc[pd.Period("2010-12")]
    new11 = ret.loc[pd.Period("2011-01"):pd.Period("2011-06")]
    new11_avg = new11[[1, 2, 3, 4, 5, 6]].mean()
    f["dec10_m1_6"] = dec10[[1, 2, 3, 4, 5, 6]].mean()
    f["new11_m1_6"] = new11_avg.mean()
    f["dec10_size"] = int(size[pd.Period("2010-12")])
    f["new11_size"] = int(size[pd.Period("2011-01"):pd.Period("2011-06")].sum())
    f["one_order_share"] = (orders.groupby("customer_id").invoice_no.nunique() == 1).mean()
    # new customers in Jan-Jun 2011 who ever ordered again
    rep = orders[orders.cohort.between(pd.Period("2011-01"), pd.Period("2011-06"))]
    f["new11_ever_back"] = (rep.groupby("customer_id").invoice_no.nunique() > 1).mean()

    fig, ax = plt.subplots(figsize=(8, 3.6))
    ks = list(range(1, 7))
    ax.plot(ks, [dec10[k] * 100 for k in ks], color=GREY, lw=2, ls="--")
    ax.plot(ks, [new11_avg[k] * 100 for k in ks], color=BLUE, lw=2)
    label_end(ax, 6, dec10[6] * 100, f"First seen Dec 2010 ({f['dec10_size']:,}):\nmostly existing customers", GREY)
    label_end(ax, 6, new11_avg[6] * 100, f"Truly new, Jan-Jun 2011 ({f['new11_size']:,})", BLUE)
    ax.set_xticks(ks, [f"Month {k}" for k in ks])
    ax.set_ylim(0, 45)
    ax.set_xlim(0.8, 8.6)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.set_ylabel("Ordered again that month")
    ax.set_title(f"After the first order, only about {new11_avg.mean():.0%} of new customers order in a given month")
    fig.savefig(CHARTS / "2_new_customer_retention.png")
    plt.close(fig)

    # ---------------- 3. customer value and concentration
    cust = q(con, "06_customer_net")
    cust = cust[cust.net_spend > 0].sort_values("net_spend", ascending=False).reset_index(drop=True)
    cust["cum_share"] = cust.net_spend.cumsum() / cust.net_spend.sum()
    n = len(cust)
    f["customers"] = n
    f["top10pct_share"] = cust.cum_share.iloc[int(n * 0.10) - 1]
    f["top1pct_share"] = cust.cum_share.iloc[int(n * 0.01) - 1]
    no_id = pd.read_sql("select sum(revenue) as r from lines where customer_id is null and line_type='product'", con).r[0]
    all_rev = pd.read_sql("select sum(revenue) as r from lines where line_type='product'", con).r[0]
    f["no_id_share"] = no_id / all_rev

    last = orders.groupby("customer_id").order_time.max()
    top = cust.head(int(n * 0.2)).set_index("customer_id")
    top["last_order"] = last.reindex(top.index)
    top["days_since"] = (DATA_END - top.last_order).dt.days
    at_risk = top[top.days_since > 90].copy()
    f["top20_count"] = len(top)
    f["at_risk_count"] = len(at_risk)
    f["at_risk_spend"] = at_risk.net_spend.sum()
    at_risk.net_spend = at_risk.net_spend.round(2)
    at_risk[["country", "net_spend", "last_order", "days_since"]].sort_values(
        "net_spend", ascending=False).to_csv(REPORTS / "at_risk_customers.csv")

    fig, ax = plt.subplots(figsize=(8, 3.6))
    xs = (cust.index + 1) / n * 100
    ax.plot(xs, cust.cum_share * 100, color=BLUE, lw=2)
    ax.plot([0, 100], [0, 100], color=GREY, lw=1, ls=":")
    xt = 10
    ax.plot([xt], [f["top10pct_share"] * 100], "o", color=BLUE, ms=5)
    ax.annotate(f"Top 10% of customers = {f['top10pct_share']:.0%} of sales", (xt, f["top10pct_share"] * 100),
                xytext=(10, -14), textcoords="offset points", fontsize=9, color=TEXT)
    ax.text(62, 52, "If every customer\nspent the same", fontsize=8.5, color=TEXT2)
    ax.set_xlabel("Customers, biggest first (%)")
    ax.set_ylabel("Share of sales (%)")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_title(f"A few customers carry the business: top 1% = {f['top1pct_share']:.0%} of sales")
    fig.savefig(CHARTS / "3_customer_concentration.png")
    plt.close(fig)

    # ---------------- 4. products: naive vs fixed best sellers
    naive = q(con, "03_products_naive")
    prod = q(con, "04_products")
    f["naive_bad"] = int((~naive.stock_code.isin(prod.stock_code.head(10))).sum())
    prod["cancel_rate"] = prod.units_cancelled / prod.units_ordered
    f["products"] = len(prod)
    pos = prod[prod.net_revenue > 0]
    f["top20pct_products_share"] = pos.net_revenue.head(int(len(pos) * 0.2)).sum() / pos.net_revenue.sum()

    # ---------------- 5. countries
    c = q(con, "02_countries")
    c["per_customer"] = c.net_revenue / c.customers
    uk = c[c.country == "United Kingdom"].iloc[0]
    f["uk_share"] = uk.net_revenue / c.net_revenue.sum()
    f["uk_per_customer"] = uk.per_customer
    abroad = c[(c.country != "United Kingdom") & (c.country != "Unspecified")]
    f["abroad_per_customer"] = abroad.net_revenue.sum() / abroad.customers.sum()

    write_report(f, naive, prod, c, at_risk)
    for k, v in f.items():
        print(f"{k:24} {v:,.3f}" if isinstance(v, float) else f"{k:24} {v}")


def write_report(f, naive, prod, c, at_risk) -> None:
    dq = (REPORTS / "data_quality.md").read_text().split("\n", 2)[2]
    naive_rows = "\n".join(f"| {i + 1} | {r.description.title()} | £{r.revenue:,.0f} | {note(r.stock_code, prod)} |"
                           for i, r in naive.iterrows())
    prod_rows = "\n".join(f"| {i + 1} | {r.description.title()} | {r.net_units:,} | £{r.net_revenue:,.0f} |"
                          for i, r in prod.head(10).iterrows())
    country_rows = "\n".join(f"| {r.country} | £{r.net_revenue:,.0f} | {r.customers:,} | £{r.per_customer:,.0f} |"
                             for r in c.head(8).itertuples())
    text = f"""# Online Retail: sales review, Dec 2010 - Dec 2011

*Real transactions of a UK online gift wholesaler (UCI Online Retail dataset, CC BY 4.0). Product sales,
net of cancellations, in £.*

## Summary

1. **The business is seasonal.** Sep-Nov 2011 brought in {f['sep_nov_share']:.0%} of the year's product sales;
   November (£{f['nov'] / 1e3:,.0f}k) was {f['nov_vs_avg']:.1f}x a typical Jan-Aug month.
2. **New customers come back, but not often.** Of customers whose first order was in Jan-Jun 2011,
   {f['new11_ever_back']:.0%} ordered again at some point, but only about {f['new11_m1_6']:.0%} order in any given later month.
3. **Sales depend on a few customers.** The top 10% of {f['customers']:,} customers bring {f['top10pct_share']:.0%} of sales;
   the top 1% bring {f['top1pct_share']:.0%}. **{f['at_risk_count']} of the top 20% ({f['top20_count']}) customers have not
   ordered in 90+ days** (spend over the year £{f['at_risk_spend'] / 1e3:,.0f}k).
4. **Overseas buyers are fewer but bigger.** The UK is {f['uk_share']:.0%} of sales; an overseas customer spends
   £{f['abroad_per_customer']:,.0f} on average against £{f['uk_per_customer']:,.0f} in the UK.

## Recommendations

| # | Action | Why |
| --- | --- | --- |
| 1 | Call the {f['at_risk_count']} lapsed high-value customers before the next season ([list](at_risk_customers.csv)) | They spent £{f['at_risk_spend'] / 1e3:,.0f}k between them; winning back a few matters more than many new sign-ups |
| 2 | A reorder reminder for new customers 30-45 days after their first order | {1 - f['new11_ever_back']:.0%} of new customers never order again, and most of the rest skip months |
| 3 | Book stock and staff for Sep-Nov by August | {f['sep_nov_share']:.0%} of sales land in three months |
| 4 | Make CustomerID required at checkout | {f['no_id_share']:.0%} of sales have no customer attached, so they can't be followed up |
| 5 | Report postage, fees and manual adjustments separately from product sales | Mixed in, postage was the "best-selling product" |

## 1. Sales by month

![Monthly sales](charts/1_monthly_sales.png)

December 2011 is left out: the data stops on 9 December. Counted as a month, it looks like a
{-f['dec11_naive_drop']:.0%} collapse. Per trading day it was £{f['dec11_per_day'] / 1e3:,.0f}k against
£{f['nov_per_day'] / 1e3:,.0f}k in November: no collapse.

## 2. Do new customers come back?

![New customer retention](charts/2_new_customer_retention.png)

Customers "first seen" in December 2010 look far more loyal ({f['dec10_m1_6']:.0%} a month against {f['new11_m1_6']:.0%}).
They are not a real cohort: the data starts on 1 December 2010, so everyone who was already a customer
appears to be "new" that month. Only customers first seen from January 2011 are truly new.

## 3. Customer concentration

![Customer concentration](charts/3_customer_concentration.png)

{f['no_id_share']:.0%} of product sales have no CustomerID; they are counted in sales totals but not here.

## 4. Best sellers

First attempt: every line with a positive quantity, any stock code.

| # | Item | Revenue | Problem |
| --- | --- | --- | --- |
{naive_rows}

{f['naive_bad']} of the top 10 shouldn't be there. Fixed: product codes only, cancellations netted off.

| # | Product | Net units | Net revenue |
| --- | --- | --- | --- |
{prod_rows}

The top 20% of {f['products']:,} products bring {f['top20pct_products_share']:.0%} of product sales.

## 5. Countries

| Country | Net sales | Customers | Per customer |
| --- | --- | --- | --- |
{country_rows}

## Data quality log

{dq}"""
    (REPORTS / "report.md").write_text(text)


def note(code, prod):
    if code in ("DOT", "POST", "C2"):
        return "postage, not a product"
    if code == "M":
        return "manual adjustments"
    row = prod[prod.stock_code == code]
    if len(row) and row.units_cancelled.iloc[0] > 0.5 * row.units_ordered.iloc[0]:
        return f"{row.units_cancelled.iloc[0]:,} of {row.units_ordered.iloc[0]:,} units cancelled"
    return "-"


if __name__ == "__main__":
    main()
