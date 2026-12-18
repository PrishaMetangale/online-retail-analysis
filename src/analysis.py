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

    naive = q(con, "03_products_naive")
    prod = q(con, "04_products")
    f["naive_bad"] = int((~naive.stock_code.isin(prod.stock_code.head(10))).sum())
    prod["cancel_rate"] = prod.units_cancelled / prod.units_ordered
    f["products"] = len(prod)
    pos = prod[prod.net_revenue > 0]
    f["top20pct_products_share"] = pos.net_revenue.head(int(len(pos) * 0.2)).sum() / pos.net_revenue.sum()

    c = q(con, "02_countries")
    c["per_customer"] = c.net_revenue / c.customers
    uk = c[c.country == "United Kingdom"].iloc[0]
    f["uk_share"] = uk.net_revenue / c.net_revenue.sum()
    f["uk_per_customer"] = uk.per_customer
    abroad = c[(c.country != "United Kingdom") & (c.country != "Unspecified")]
    f["abroad_per_customer"] = abroad.net_revenue.sum() / abroad.customers.sum()

    for k, v in f.items():
        print(f"{k:24} {v:,.3f}" if isinstance(v, float) else f"{k:24} {v}")


if __name__ == "__main__":
    main()
