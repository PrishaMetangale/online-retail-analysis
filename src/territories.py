"""Territory review: who kept up with the season, which markets lean on one customer,
and how often a sale gets reversed in a later month.

    python src/territories.py   -> reports/territories.md, reports/charts/4_territory_growth.png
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
BLUE, ORANGE, GREY, TEXT, TEXT2, GRID = "#257de0", "#f47230", "#9c9c9c", "#191919", "#666666", "#e6e6e6"
MIN_SALES = 30_000   # spring + autumn; smaller markets swing too much to compare


def match_cancellations(sales: pd.DataFrame, cancels: pd.DataFrame) -> pd.DataFrame:
    """Pair each cancellation with the most recent earlier sale of the same item to the same customer.
    Cancellation invoices don't say which order they reverse, so this is the closest match the data allows."""
    s = sales.sort_values("invoice_date")[["invoice_date", "customer_id", "stock_code"]] \
        .rename(columns={"invoice_date": "sale_date"})
    c = cancels.sort_values("invoice_date")
    m = pd.merge_asof(c, s, left_on="invoice_date", right_on="sale_date",
                      by=["customer_id", "stock_code"], direction="backward")
    m["later_month"] = m.sale_date.notna() & (
        m.invoice_date.dt.to_period("M") != m.sale_date.dt.to_period("M"))
    m["days_after_sale"] = (m.invoice_date - m.sale_date).dt.days
    return m


def main() -> None:
    con = sqlite3.connect(DB)
    f = {}

    # 1. who kept up with the season
    t = pd.read_sql((SQL / "07_territory_seasons.sql").read_text(), con)
    f["company_growth"] = (t.autumn.sum() / t.spring.sum() - 1) * 100
    t = t[t.spring + t.autumn >= MIN_SALES].copy()
    t["growth"] = (t.autumn / t.spring - 1) * 100
    t["vs_company"] = t.growth - f["company_growth"]
    t = t.sort_values("growth")

    fig, ax = plt.subplots(figsize=(8, 3.4))
    colors = [BLUE if g >= f["company_growth"] else ORANGE for g in t.growth]
    ax.barh(t.country, t.growth, color=colors, height=0.6)
    ax.axvline(f["company_growth"], color=TEXT2, lw=1, ls="--")
    ax.text(f["company_growth"] + 2, len(t) - 0.45, f"whole company +{f['company_growth']:.0f}%",
            fontsize=8.5, color=TEXT2, va="center")
    for i, g in enumerate(t.growth):
        ax.text(g + (3 if g >= 0 else -3), i, f"{g:+.0f}%", va="center", ha="left" if g >= 0 else "right",
                fontsize=9, color=TEXT)
    ax.axvline(0, color=GRID, lw=1)
    ax.set_xlim(min(-25, t.growth.min() - 20), t.growth.max() + 30)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(GRID)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=TEXT2)
    ax.set_xlabel("Autumn vs spring 2011 net sales", color=TEXT2)
    ax.set_title("Same season, different results: Germany and Australia fell behind the company's lift",
                 loc="left", fontsize=11, fontweight="bold")
    (REPORTS / "charts").mkdir(parents=True, exist_ok=True)
    fig.savefig(REPORTS / "charts" / "4_territory_growth.png", dpi=200, bbox_inches="tight")
    plt.close(fig)

    # 2. markets that lean on one customer
    cc = pd.read_sql((SQL / "08_customer_by_country.sql").read_text(), con)
    cc = cc[cc.net_sales > 0]
    dep = cc.groupby("country").agg(net_sales=("net_sales", "sum"), customers=("customer_id", "nunique"),
                                    top_customer=("net_sales", "max"))
    dep["top_share"] = dep.top_customer / dep.net_sales * 100
    dep = dep[dep.net_sales >= 15_000].sort_values("net_sales", ascending=False)
    overseas = dep.drop(index="United Kingdom", errors="ignore").head(10)
    f["one_customer_markets"] = int((overseas.top_share > 50).sum())

    # 3. sales reversed in a later month
    d = pd.read_sql("""select stock_code, revenue, invoice_date, customer_id, is_cancel from lines
                       where line_type = 'product' and customer_id is not null""", con, parse_dates=["invoice_date"])
    m = match_cancellations(d[d.is_cancel == 0], d[d.is_cancel == 1])
    found = m.sale_date.notna()
    f["cancel_value"] = -m.revenue.sum()
    f["matched_share"] = m[found].revenue.sum() / m.revenue.sum() * 100
    f["later_share"] = m[m.later_month].revenue.sum() / m[found].revenue.sum() * 100
    f["median_days"] = m[found].days_after_sale.median()
    f["unmatched_value"] = -m[~found].revenue.sum()

    rows = "\n".join(f"| {r.country} | £{r.spring:,.0f} | £{r.autumn:,.0f} | {r.growth:+.0f}% | {r.vs_company:+.0f} pts |"
                     for r in t.sort_values("growth", ascending=False).itertuples())
    dep_rows = "\n".join(f"| {c} | £{r.net_sales:,.0f} | {int(r.customers)} | {r.top_share:.0f}% |"
                         for c, r in overseas.iterrows())
    text = f"""# Territory review

*Countries treated as sales territories. Product sales only, net of cancellations. Same data as [report.md](report.md).*

## Summary

1. **Judge growth against the season, not against zero.** The whole company grew {f['company_growth']:.0f}% from spring
   (Mar-May) to autumn (Sep-Nov) 2011. Against that, Germany's +{t.set_index('country').growth.get('Germany', 0):.0f}% is a miss,
   and Australia actually shrank.
2. **{f['one_customer_markets']} of the 10 biggest overseas markets get more than half their sales from one customer.**
   Those markets are really single accounts: one lost customer and the territory collapses.
3. **{f['later_share']:.0f}% of cancelled value is cancelled in a later month than the sale** (median {f['median_days']:.0f} days
   after it). A monthly sales report run on the 1st is overstated until those reversals arrive.
4. **£{f['unmatched_value']:,.0f} of cancellations can't be traced to any sale in the data**, most likely orders placed before
   December 2010. Any rule that reverses credit for a cancelled sale needs to say what happens to these.

## 1. Who kept up with the season

![Territory growth](charts/4_territory_growth.png)

| Territory | Spring 2011 | Autumn 2011 | Growth | vs company |
| --- | --- | --- | --- | --- |
{rows}

Territories with under £{MIN_SALES:,} across both seasons are left out: a single order swings them.

## 2. Markets that lean on one customer

| Territory | Net sales | Customers | Top customer's share |
| --- | --- | --- | --- |
{dep_rows}

## 3. Sales reversed after the month closed

Cancellation invoices don't record which order they reverse, so each one is matched to the most recent earlier sale
of the same item to the same customer. {f['matched_share']:.0f}% of cancelled value finds a match.

| | Value |
| --- | --- |
| Cancelled sales (customers known) | £{f['cancel_value']:,.0f} |
| Cancelled in a later month than the sale | {f['later_share']:.0f}% |
| Median days from sale to cancellation | {f['median_days']:.0f} |
| Cancellations with no matching sale | £{f['unmatched_value']:,.0f} |

## What I'd change

| # | Change | Why |
| --- | --- | --- |
| 1 | Set each territory's goal as a share of the company's seasonal lift | Raw growth rewards everyone in autumn and punishes everyone in spring |
| 2 | Report single-customer territories as key accounts, with their own review | A territory with one customer is an account, not a market |
| 3 | Re-state last month's sales when late cancellations arrive, or report with a 30-day lag | {f['later_share']:.0f}% of reversals land after the month closes |
| 4 | Decide upfront how to treat cancellations that match no recorded sale | £{f['unmatched_value']:,.0f} here had nowhere to go |
"""
    (REPORTS / "territories.md").write_text(text)
    for k, v in f.items():
        print(f"{k:22} {v:,.2f}" if isinstance(v, float) else f"{k:22} {v}")


if __name__ == "__main__":
    main()
