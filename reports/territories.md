# Territory review

*Countries treated as sales territories. Product sales only, net of cancellations. Same data as [report.md](report.md).*

## Summary

1. **Judge growth against the season, not against zero.** The whole company grew 85% from spring
   (Mar-May) to autumn (Sep-Nov) 2011. Against that, Germany's +44% is a miss,
   and Australia actually shrank.
2. **5 of the 10 biggest overseas markets get more than half their sales from one customer.**
   Those markets are really single accounts: one lost customer and the territory collapses.
3. **18% of cancelled value is cancelled in a later month than the sale** (median 9 days
   after it). A monthly sales report run on the 1st is overstated until those reversals arrive.
4. **£22,166 of cancellations can't be traced to any sale in the data**, most likely orders placed before
   December 2010. Any rule that reverses credit for a cancelled sale needs to say what happens to these.

## 1. Who kept up with the season

![Territory growth](charts/4_territory_growth.png)

| Territory | Spring 2011 | Autumn 2011 | Growth | vs company |
| --- | --- | --- | --- | --- |
| France | £33,493 | £73,790 | +120% | +35 pts |
| EIRE | £43,220 | £94,163 | +118% | +33 pts |
| United Kingdom | £1,606,089 | £2,996,040 | +87% | +2 pts |
| Netherlands | £54,036 | £92,851 | +72% | -13 pts |
| Germany | £46,845 | £67,449 | +44% | -41 pts |
| Australia | £30,667 | £29,251 | -5% | -90 pts |

Territories with under £30,000 across both seasons are left out: a single order swings them.

## 2. Markets that lean on one customer

| Territory | Net sales | Customers | Top customer's share |
| --- | --- | --- | --- |
| Netherlands | £283,480 | 9 | 98% |
| EIRE | £246,732 | 3 | 52% |
| Germany | £200,627 | 94 | 8% |
| France | £181,386 | 87 | 10% |
| Australia | £136,922 | 9 | 90% |
| Switzerland | £51,859 | 21 | 21% |
| Spain | £51,747 | 29 | 23% |
| Belgium | £36,663 | 25 | 13% |
| Japan | £35,420 | 8 | 59% |
| Sweden | £35,166 | 8 | 86% |

## 3. Sales reversed after the month closed

Cancellation invoices don't record which order they reverse, so each one is matched to the most recent earlier sale
of the same item to the same customer. 95% of cancelled value finds a match.

| | Value |
| --- | --- |
| Cancelled sales (customers known) | £471,751 |
| Cancelled in a later month than the sale | 18% |
| Median days from sale to cancellation | 9 |
| Cancellations with no matching sale | £22,166 |

## What I'd change

| # | Change | Why |
| --- | --- | --- |
| 1 | Set each territory's goal as a share of the company's seasonal lift | Raw growth rewards everyone in autumn and punishes everyone in spring |
| 2 | Report single-customer territories as key accounts, with their own review | A territory with one customer is an account, not a market |
| 3 | Re-state last month's sales when late cancellations arrive, or report with a 30-day lag | 18% of reversals land after the month closes |
| 4 | Decide upfront how to treat cancellations that match no recorded sale | £22,166 here had nowhere to go |
