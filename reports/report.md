# Online Retail: sales review, Dec 2010 - Dec 2011

*Real transactions of a UK online gift wholesaler (UCI Online Retail dataset, CC BY 4.0). Product sales,
net of cancellations, in £.*

## Summary

1. **The business is seasonal.** Sep-Nov 2011 brought in 38% of the year's product sales;
   November (£1,427k) was 2.3x a typical Jan-Aug month.
2. **New customers come back, but not often.** Of customers whose first order was in Jan-Jun 2011,
   73% ordered again at some point, but only about 22% order in any given later month.
3. **Sales depend on a few customers.** The top 10% of 4,321 customers bring 60% of sales;
   the top 1% bring 30%. **63 of the top 20% (864) customers have not
   ordered in 90+ days** (spend over the year £266k).
4. **Overseas buyers are fewer but bigger.** The UK is 85% of sales; an overseas customer spends
   £3,503 on average against £2,101 in the UK.

## Recommendations

| # | Action | Why |
| --- | --- | --- |
| 1 | Call the 63 lapsed high-value customers before the next season ([list](at_risk_customers.csv)) | They spent £266k between them; winning back a few matters more than many new sign-ups |
| 2 | A reorder reminder for new customers 30-45 days after their first order | 27% of new customers never order again, and most of the rest skip months |
| 3 | Book stock and staff for Sep-Nov by August | 38% of sales land in three months |
| 4 | Make CustomerID required at checkout | 15% of sales have no customer attached, so they can't be followed up |
| 5 | Report postage, fees and manual adjustments separately from product sales | Mixed in, postage was the "best-selling product" |

## 1. Sales by month

![Monthly sales](charts/1_monthly_sales.png)

December 2011 is left out: the data stops on 9 December. Counted as a month, it looks like a
69% collapse. Per trading day it was £55k against
£55k in November: no collapse.

## 2. Do new customers come back?

![New customer retention](charts/2_new_customer_retention.png)

Customers "first seen" in December 2010 look far more loyal (37% a month against 22%).
They are not a real cohort: the data starts on 1 December 2010, so everyone who was already a customer
appears to be "new" that month. Only customers first seen from January 2011 are truly new.

## 3. Customer concentration

![Customer concentration](charts/3_customer_concentration.png)

15% of product sales have no CustomerID; they are counted in sales totals but not here.

## 4. Best sellers

First attempt: every line with a positive quantity, any stock code.

| # | Item | Revenue | Problem |
| --- | --- | --- | --- |
| 1 | Dotcom Postage | £206,249 | postage, not a product |
| 2 | Regency Cakestand 3 Tier | £174,157 | - |
| 3 | Paper Craft , Little Birdie | £168,470 | 80,995 of 80,995 units cancelled |
| 4 | White Hanging Heart T-Light Holder | £104,463 | - |
| 5 | Party Bunting | £99,445 | - |
| 6 | Jumbo Bag Red Retrospot | £94,160 | - |
| 7 | Medium Ceramic Top Storage Jar | £81,701 | 74,494 of 78,033 units cancelled |
| 8 | Postage | £78,102 | postage, not a product |
| 9 | Manual | £77,750 | manual adjustments |
| 10 | Rabbit Night Light | £66,870 | - |

5 of the top 10 shouldn't be there. Fixed: product codes only, cancellations netted off.

| # | Product | Net units | Net revenue |
| --- | --- | --- | --- |
| 1 | Regency Cakestand 3 Tier | 12,996 | £164,459 |
| 2 | Party Bunting | 18,006 | £98,244 |
| 3 | White Hanging Heart T-Light Holder | 35,063 | £97,838 |
| 4 | Jumbo Bag Red Retrospot | 47,256 | £92,176 |
| 5 | Rabbit Night Light | 30,631 | £66,662 |
| 6 | Paper Chain Kit 50'S Christmas  | 18,876 | £63,715 |
| 7 | Assorted Colour Bird Ornament | 36,282 | £58,792 |
| 8 | Chilli Lights | 10,222 | £53,747 |
| 9 | Picnic Basket Wicker Small | 1,862 | £51,024 |
| 10 | Small Popcorn Holder | 56,427 | £50,968 |

The top 20% of 3,914 products bring 78% of product sales.

## 5. Countries

| Country | Net sales | Customers | Per customer |
| --- | --- | --- | --- |
| United Kingdom | £8,280,992 | 3,942 | £2,101 |
| Netherlands | £283,480 | 9 | £31,498 |
| EIRE | £259,380 | 3 | £86,460 |
| Germany | £200,620 | 95 | £2,112 |
| France | £182,077 | 87 | £2,093 |
| Australia | £136,922 | 9 | £15,214 |
| Switzerland | £52,483 | 21 | £2,499 |
| Spain | £51,747 | 30 | £1,725 |

## Data quality log

Raw: 541,909 rows, £9,747,748 if every line is summed as it stands. Clean: 534,129 rows.

| Rule | Rows | Revenue on those rows (£) | Action |
| --- | --- | --- | --- |
| Exact duplicate rows | 5,268 | 21,741 | removed |
| Unit price zero or negative | 2,512 | -22,124 | removed: write-offs and bad-debt adjustments, not sales |
| Postage and carriage lines | 2,102 | 279,462 | kept, tagged 'shipping' |
| Fees and manual adjustments | 855 | -302,251 | kept, tagged: Amazon fees, bank charges, manual entries, discounts |
| Cancellation lines | 9,251 | -893,980 | kept as negative quantities, so they net off the original order |
| Missing CustomerID | 132,565 | 1,469,612 | kept for revenue; left out of customer analysis |
| Partial last month (data ends 09 Dec 2011) | 25,192 | 432,701 | left out of monthly trends |
