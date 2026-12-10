# Dataset Information: Bangladesh Country-Wise Export Statistics (Export Promotion Bureau)

## 1. Source

- Publisher: Export Promotion Bureau (EPB), Bangladesh, the government agency for export promotion under the Ministry of Commerce.
- Page: https://epb.gov.bd/views/epb-export-data
- Series used: "Country Wise Export (Goods)" releases, downloaded as Excel workbooks.
- Local copy: `data/raw_data/` (230 files; 229 spreadsheets and one screenshot).

## 2. What the files contain (verified by inspection)

An inspection of one workbook (FY2017-18, July to October) showed six sheets: `Country Details`, `Country Summary`, `2 Digit`, `4 Digit`, `6 Digit` and `8 Digit`. In `Country Details`, each destination country row is followed by the Harmonized System (HS) rows for products exported to that country at 2, 4, 6 and 8 digits, with a value in US dollars. The `8 Digit` sheet holds unrounded values; `Country Details` rounds to two decimals. The `Country Summary` sheet in that file looked misaligned and is not used.

Not yet verified (to be checked during processing): the older `.xls` layouts, whether quantities appear, the meaning of release numbers and part numbers, the HS edition in force per year, and whether aggregate or regional rows are mixed with countries.

## 3. Coverage (from file names)

| Fiscal year | Files | Observation |
|---|---|---|
| 2010-11 | 1 | July to March only |
| 2011-12, 2012-13, 2014-15, 2016-17, 2017-18, 2019-20, 2021-22, 2023-24, 2024-25 | 12 each | Cumulative July-start releases, apparently complete through June |
| 2013-14 | 1 | Single file; content to check |
| 2015-16 | 72 | 12 releases in 6 parts each |
| 2018-19, 2020-21, 2025-26 | 13 each | One extra file (possible revision or screenshot) |
| 2022-23 | 5 | July to November only; no full-year file by name |
| 2026-27 | 4 | July to October only |

The releases are cumulative from July (fiscal year start): July, July-August, and so on. They must not be added together. A full-year value comes from the July-June release. At most about 13 or 14 complete fiscal years are expected, to be confirmed.

## 4. How the data are collected

Our understanding is that EPB compiles export statistics from administrative records of exports shipped through customs and banking channels, and publishes them by destination and by HS product. I could not open the EPB page from this machine because the website presented a certificate error, so the following must be confirmed from EPB documentation or by opening the page in a browser before the paper states it as fact:

1. which underlying records EPB uses (customs declarations, bank export-proceeds records, or both);
2. the value basis (probably FOB in US dollars);
3. the revision policy;
4. which HS edition applies by year.

In the paper this is described as "official administrative statistics published by the Export Promotion Bureau", with the compilation method cited to the agency's own documentation once verified.

## 5. Are the data real? Authenticity and quality assessment

What supports authenticity:
- The files are downloaded from the agency's own site, named by release, and have consistent internal structure (country blocks with HS hierarchies).
- The hierarchical structure allows arithmetic reconciliation: the sum of 8-digit values within a 6-digit code should equal the 6-digit value (up to rounding), and so on up to the chapter and the total.

What we will test before relying on them (processing step 3):
1. Reconciliation across HS levels and across country blocks.
2. Comparison of annual totals with an independent source (Bangladesh Bank or UN Comtrade mirror data for Bangladesh), with the gap reported.
3. Monotonic growth of cumulative releases within a fiscal year.
4. Duplicate periods across files, with the latest release kept.
5. Outliers, unit changes and HS reclassification breaks.

Known limitations:
- Official statistics can be revised, and the vintage used is whichever was downloaded.
- Product codes change across HS editions, which creates artificial entries and exits.
- Value only (no price or quantity) limits explanation of growth.
- Re-exports, valuation and exchange-rate effects are not separable.
- Short panel.

## 6. Derived tables

| Table | Unit of observation | Use |
|---|---|---|
| `hs2_annual` | Chapter x fiscal year | Context, concentration, sector view |
| `hs4_annual` | Heading x fiscal year | Robustness, aggregation sensitivity |
| `hs6_annual` | Subheading x fiscal year | Main analysis |
| `hs8_annual` | Tariff line x fiscal year | Robustness, fine-grained products |

Each table carries the value in US dollars, number of destination markets, and flags for partial or revised years.

## 7. Citation and use

Cite as: Export Promotion Bureau, Bangladesh. Country Wise Export (Goods) statistics, fiscal years 2010-11 to 2026-27. https://epb.gov.bd/views/epb-export-data. Accessed [date to be inserted]. Follow the publisher's terms of use and do not imply endorsement.

## Scope note (2026-12-09)

The study uses the 8-digit (HS-8) series only. The 2-, 4- and 6-digit files are not used. Reason: HS-2, HS-4 and HS-8 totals reconcile in all 14 full-year releases, but the native HS-6 sheet is short by up to about 3% in FY2023-24 to FY2025-26, so HS-8 is the most complete product level. Full-year releases are missing for FY2010-11 and FY2022-23.

## Update 2026-12-10

- Coverage: 15 full fiscal years, FY2011-12 to FY2025-26 (FY2022-23 added from the author's own copy). Panel: 5,347 HS-8 codes.
- Quantity and Taka columns are mostly empty in the source tables; a Taka value was derived from a calendar-year exchange-rate table (`exchange_rate_taka_per_usd.csv`, approximate) and did not improve any model.
- Revision warning: the totals for FY2022-23 (US$46.43 bn) and FY2023-24 (US$44.47 bn) appear to be post-revision EPB figures (first announced about US$55.55 bn for FY2022-23), while earlier years are unrevised. See `outputs/final_data_checks.md`.
- Code continuity: 10% of rows are first appearances in edition-change years; 48% of codes have gaps; 888 codes (1.7% of value) are absent for one year at FY2017-18. Region code BL (2.5% of exports) is unidentified.
- The HS-8 panel table was built on Kaggle (notebook `notebook92e433c5f9`) and has not been copied into this folder; rebuild it with `code/kaggle/nb03_parse_annual_tables.py`.
