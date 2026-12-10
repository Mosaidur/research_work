# Plan: Taka values, exchange rate and destination-region features

Decision (2026-12-09): add the Taka value and exchange rate as a robustness layer, and add destination-region features as a modelling layer. US$ stays the primary measure.

## Steps

| # | Step | Output | Status |
|---|---|---|---|
| 1 | Source the annual Taka per US$ rate | `data/dataset/exchange_rate_taka_per_usd.csv` | Done, with limits below |
| 2 | Derive `value_taka` = US$ value x fiscal-year rate, per product-year | `hs8_value_taka_panel.csv.gz` (Kaggle output) | DONE (live run 2026-12-10); file on Kaggle, not copied locally |
| 3 | Map each destination country code to a region (EU, UK, US, Canada, Asia, Middle East and North Africa, other) | region table inside nb08, unmapped codes printed for review | DONE; 91% of export value mapped; code BL (2.5%) to identify |
| 4 | Region features: share of sales to each region and growth of sales to each region | 14 new columns | DONE; leakage test PASS |
| 5 | Exchange-rate feature: change in the rate against last year | 1 new column | DONE (fx_chg); likely acts as a year proxy |
| 6 | Taka label: high growth defined on Taka value (same 20 percent, 2-year, base rules) | `y_taka`, prevalence and overlap with US$ label | DONE; prevalence 0.279 vs 0.234; no US$-only positives |
| 7 | Compare on the same models and test years: (a) base, (b) richer, (c) richer + region + rate, (d) Taka label | tables, paired differences | DONE in a live session; commit run pending (queue) |
| 8 | Write results, update documentation and activity log | `outputs/stage4_richer_region_taka_results.md`, `ACTIVITY_LOG.md` | DONE; DATASET_INFORMATION.md update still pending |

Outcome: richer features give small consistent PR-AUC gains (+0.0003 to +0.011); region and exchange-rate features add nothing measurable (differences within +-0.008, mixed sign); the Taka label has higher PR-AUC only because its base rate is higher. Decision: keep US$ label and the rich set; region and rate features dropped from the main model; Taka label as a robustness table.

## Source and limits of the exchange rate

- Source: World Bank, Official exchange rate (LCU per US$, period average), indicator PA.NUS.FCRF, Bangladesh, read from the World Bank API on 2026-12-09. These are calendar-year averages.
- A July-June fiscal-year average was not available: Bangladesh Bank and CEIC pages could not be read from this environment.
- Method used: the fiscal-year rate is the mean of the two calendar-year averages that the fiscal year spans (for example FY2022-23 = mean of 2022 and 2023). This is an approximation. It is least accurate in years of fast depreciation (FY2022-23 and FY2023-24).
- FY2025-26 uses the 2025 average, because the 2026 average is not published.
- To tighten this, replace the table with Bangladesh Bank monthly averages aggregated to July-June, when they can be accessed. The code reads the table from a file, so only the CSV changes.
- `value_taka` is derived. EPB reports Taka only in the FY2015-16 files, so it must be described as US$ value converted at an annual average rate.

## How the results will be used in the paper

- Region and rate features: reported in a feature-set comparison table. They are kept only if the paired differences over test years support it.
- Taka label: reported as a robustness table, never as the main result.
