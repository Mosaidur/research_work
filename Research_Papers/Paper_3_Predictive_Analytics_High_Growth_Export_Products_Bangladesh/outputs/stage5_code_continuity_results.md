# Stage 5: HS-8 code continuity and edition-change check

Source: Kaggle notebook `notebook92e433c5f9`, cell nb09 (`code/kaggle/nb09_code_continuity.py`), interactive session, 2026-12-10. Uses the HS-8 panel (5,347 codes, 15 fiscal years) and the horizon-2 training table (9,565 eligible product-origin rows). Output file on Kaggle: `code_continuity.csv`.

Definitions: birth = first fiscal year a code has positive exports; death = the previous year was its last positive year. "Births in dead 6-dig / 4-dig" = share of that year's births whose first 6 (or 4) digits match a code that died the year before; a high share points to code splits or renames, not new products. Fiscal year is shown by start year (2012 = FY2012-13). The HS editions took effect in January 2012, 2017 and 2022, so the fiscal years starting 2012, 2017 and 2022 are the ones to watch (my reading of the edition dates; to be confirmed against the WCO tables).

## 1. Year by year

| FY start | Codes present | Births | Births, % of year's value | Deaths (last seen prior year) | Deaths, % of prior value | Births sharing 6 digits with a death | Births sharing 4 digits with a death |
|---|---|---|---|---|---|---|---|
| 2012 | 2013 | 664 | 3.33 | 171 | 2.98 | 0.03 | 0.21 |
| 2013 | 1962 | 423 | 0.12 | 132 | 0.07 | 0.04 | 0.19 |
| 2014 | 2052 | 385 | 0.10 | 157 | 0.04 | 0.03 | 0.19 |
| 2015 | 2092 | 335 | 0.18 | 153 | 0.08 | 0.05 | 0.19 |
| 2016 | 2268 | 315 | 0.14 | 181 | 0.05 | 0.05 | 0.27 |
| 2017 | 1770 | 178 | 0.08 | 276 | 0.41 | 0.05 | 0.33 |
| 2018 | 1906 | 135 | 0.04 | 108 | 0.03 | 0.09 | 0.24 |
| 2019 | 1773 | 121 | 0.03 | 155 | 0.42 | 0.04 | 0.30 |
| 2020 | 1845 | 112 | 0.16 | 122 | 0.02 | 0.04 | 0.24 |
| 2021 | 2021 | 129 | 0.04 | 122 | 0.03 | 0.07 | 0.22 |
| 2022 | 2210 | 205 | 0.17 | 196 | 0.09 | 0.08 | 0.35 |
| 2023 | 2386 | 174 | 0.01 | 252 | 0.03 | 0.06 | 0.26 |
| 2024 | 2420 | 163 | 0.02 | 355 | 0.05 | 0.06 | 0.41 |
| 2025 | 2399 | 141 | 0.01 | 568 | 0.18 | 0.16 | 0.57 |

Whole panel: 5,347 codes; 2,580 (48%) have at least one year of absence between their first and last year; 1,293 appear in a single year only; only 620 appear in all 15 years.

## 2. Does an edition change distort the label?

| Group (horizon-2 rows) | Rows | Positives | Positive rate |
|---|---|---|---|
| First seen in an edition year (2012, 2017, 2022) | 941 | 188 | 0.200 |
| All other codes | 8,624 | 2,077 | 0.241 |

Share of positives that are edition-year births, by origin: 2013 0.000, 2014 0.068, 2015 0.078, 2016 0.054, 2017 0.083, 2018 0.096, 2019 0.088, 2020 0.080, 2021 0.099, 2022 0.120, 2023 0.138.
Prevalence without edition-year births: 0.241 (8,624 rows), against 0.237 with them.

Positive rate by years since first seen: age 3: 0.239 (953 rows); 4-5: 0.239 (1,901); 6-8: 0.199 (2,638); 9 or more: 0.260 (4,073).

## 3. Reading

- Edition changes do not explain the weak signal. Edition-year births are 10% of rows, have a slightly lower (not higher) positive rate, and removing them moves prevalence from 0.237 to 0.241. Births and deaths carry 0.01% to 0.2% of export value in every year except the first transition (2012: 3.3% of value in births, 3.0% in deaths), so the value totals are not distorted.
- Few births look like renamed codes at 6 digits (3% to 9%, rising to 16% in 2025), more at 4 digits (19% to 57%). The 4-digit overlap is expected, because new codes usually appear inside an existing heading. The rising 2024 and 2025 figures (41%, 57%) come with 355 and 568 deaths in those years; the 2025 deaths hold only 0.18% of value. This is consistent with an HS 2027-type split or with codes simply dropping out of the latest file; it needs a look at the dying codes before the final run.
- The strongest signal of a data-structure problem is not the editions but file coverage: the count of codes present falls from 2,268 (FY2016-17) to 1,770 (FY2017-18), when the files change from the older .xls layout to the .xlsx layout, and recovers slowly to 2,420 by FY2024-25. Only 276 codes die in 2017, so most of the 498 missing codes come back later. That points to the newer files listing fewer small codes, or to the parser missing some rows, and it also explains much of the 2,580 codes with gaps. The checks that follow from this are (a) compare FY2016-17 and FY2017-18 code lists and values for the dropped codes, and (b) rerun the model with codes below a size floor (for example US$100,000 in two consecutive years) to see whether results change.
- The product panel is intermittent: nearly half of the codes have gaps and a quarter appear once. The label already needs a base of at least US$100,000, an age of 3 years and a positive previous year, so most of this noise is filtered out of the 9,565 modelling rows, but not all.

Update 2026-12-10: the FY2017-18 drop was investigated in outputs/stage6_coverage_drop_results.md (888 codes absent for a year, 180 of them at or above US$100k; not a file cutoff).

## 4. Decision and open items

- Keep the HS-8 unit as defined. No concordance rebuild is needed for the main results, because the edition effect on the label is small. Report the check in the data section.
- Open: file-era coverage drop in FY2017-18 (investigate the dropped codes), the 2024 to 2025 deaths, and confirmation of edition dates and any HS-8 correlation tables from the national tariff (NBR) or EPB. Not done: a full code-by-code concordance.
- Next planned check: label sensitivity (growth threshold, base size, horizons 1 and 3, with and without FY2022-23).
