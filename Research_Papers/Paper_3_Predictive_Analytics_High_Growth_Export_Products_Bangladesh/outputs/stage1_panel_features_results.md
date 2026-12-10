# Stage 1 results: HS-8 panel, Table 1, labels, leakage test

Source: Kaggle notebook `notebook92e433c5f9`, version 9 (private), run on 2026-12-09. Data: 15 full-year EPB releases FY2011-12 to FY2025-26, HS-8 level only. Fiscal year is indexed by its start year.

## Table 1. Descriptives (HS-8, products with positive value)

| FY start | Total (US$ bn) | Products | HHI | Top-10 share | Top chapter | Top-chapter share | Median product (US$) | First seen | Last seen |
|---|---|---|---|---|---|---|---|---|---|
| 2011 | 24.23 | 1867 | 0.0712 | 0.618 | 62 | 0.396 | 57,200 | 1867 | 171 |
| 2012 | 26.93 | 2013 | 0.0730 | 0.624 | 62 | 0.410 | 58,526 | 664 | 132 |
| 2013 | 30.06 | 1962 | 0.0737 | 0.623 | 62 | 0.414 | 61,558 | 423 | 157 |
| 2014 | 31.08 | 2052 | 0.0724 | 0.612 | 62 | 0.420 | 72,886 | 385 | 153 |
| 2015 | 34.11 | 2092 | 0.0664 | 0.591 | 62 | 0.432 | 72,796 | 335 | 181 |
| 2016 | 34.66 | 2268 | 0.0584 | 0.572 | 62 | 0.415 | 75,764 | 315 | 276 |
| 2017 | 36.67 | 1770 | 0.0611 | 0.584 | 62 | 0.421 | 92,971 | 178 | 108 |
| 2018 | 40.54 | 1906 | 0.0604 | 0.587 | 62 | 0.425 | 82,997 | 135 | 155 |
| 2019 | 33.67 | 1773 | 0.0565 | 0.571 | 62 | 0.417 | 113,962 | 121 | 122 |
| 2020 | 38.76 | 1845 | 0.0539 | 0.557 | 61 | 0.438 | 134,141 | 112 | 122 |
| 2021 | 52.08 | 2021 | 0.0534 | 0.560 | 61 | 0.446 | 137,299 | 129 | 196 |
| 2022 | 46.43 | 2210 | 0.0515 | 0.553 | 61 | 0.438 | 86,437 | 205 | 252 |
| 2023 | 44.47 | 2386 | 0.0475 | 0.537 | 61 | 0.434 | 66,946 | 174 | 355 |
| 2024 | 48.28 | 2420 | 0.0469 | 0.534 | 61 | 0.438 | 72,476 | 163 | 568 |
| 2025 | 48.00 | 2399 | 0.0445 | 0.522 | 61 | 0.430 | 71,194 | 141 | n/a |

"First seen" counts products whose first positive year is that year (all 1,867 in 2011 are the initial stock). "Last seen" counts products whose last positive year is that year. The jump in "last seen" in 2023 and 2024 (355, 568) is not yet explained; it may be genuine exits or code changes between HS editions, and it is checked in the code-continuity step.

## Label design used in this run

- Origin t, horizon h = 2 years, minimum base B_min = US$100,000 at t, high growth = CAGR from t to t+2 of at least 20 percent, and no year in (t, t+2] below the base value.
- Eligible: base at or above B_min, at least 3 years since first positive value, positive value at t-1.
- Origins 2013 to 2023 (labels need t+2 up to 2025): 9,565 product-origin rows.

| Origin | Eligible | High growth | Prevalence |
|---|---|---|---|
| 2013 | 706 | 175 | 0.248 |
| 2014 | 795 | 236 | 0.297 |
| 2015 | 849 | 180 | 0.212 |
| 2016 | 909 | 202 | 0.222 |
| 2017 | 790 | 157 | 0.199 |
| 2018 | 819 | 125 | 0.153 |
| 2019 | 839 | 308 | 0.367 |
| 2020 | 911 | 251 | 0.276 |
| 2021 | 976 | 203 | 0.208 |
| 2022 | 966 | 225 | 0.233 |
| 2023 | 1005 | 203 | 0.202 |

## Leakage test

For every origin, all data after the origin was replaced with random values; the 28 features did not change. Result: PASS.

Features (28): log value, growth in the last two years, 3-year CAGR, volatility, trend slope, share of total, value rank, market count and its change, top-market share, years since first export, years with positive value in the last 5, chapter growth, total export growth, previous-window high-growth flag, and 12 chapter indicators (chosen from the first three years only).
