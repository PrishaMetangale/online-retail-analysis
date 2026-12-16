# Data quality log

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
