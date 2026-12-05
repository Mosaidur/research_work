# Implementation plan: K. H. Rahman (2026), dynamics of export performance and economic resilience in Bangladesh

**Evidence status: ABSTRACT-ONLY access** (RePEc). Known: six sectors (RMG, jute, tea, leather, fish, pharmaceuticals), 2010-2024; RMG above 80% of receipts; others growing but unstable; descriptive statistics, trend analysis, Pearson correlation, regression (specification not stated). Unknown: data source, regression specification, resilience definition, variables. This is a descriptive/context paper; the plan implements a sector-resilience analysis that is consistent with the abstract and uses it as a data-validation and sector-selection step. Items marked [FULL-TEXT] need confirmation. Do not claim the paper's regression is reproduced.

## 1. Goal of adapting this paper
- Reproduce the descriptive sector picture (shares, growth, volatility) from EPB data for 2010-2024 and extend it to FY2025-26 at HS level, as a sanity check and to select non-RMG candidate series for forecasting.
- Build resilience metrics (volatility, drawdown and recovery after shocks) by sector and destination.

## 2. Data required and mapping to EPB fields
- EPB: value_usd by fiscal_year and fiscal-month; HS chapter mapping to the six sectors: RMG (HS61, 62, 63), jute (HS53 and 5607/5702 etc.), tea (HS0902), leather (HS41, 42, 64), fish (HS03, 1604-1605), pharmaceuticals (HS30). Sector-to-HS mapping needs [FULL-TEXT] for the author's definitions.
- Optional macro: GDP growth, exchange rate for regression/correlation (WDI, Bangladesh Bank).
- Reconciliation totals: EPB/Bangladesh Bank published sector receipts.

## 3. Preprocessing specific to this method
1. Annual FY sector series by HS-to-sector mapping (HS4 for jute/tea/fish product codes); verify mapping against HS revision changes.
2. Compute shares, YoY growth, CAGR, and rolling volatility; log-differences for correlation.
3. Define shock windows: FY2019-20 (COVID), FY2024-25; baseline pre-shock level for recovery measures.
4. Use nominal US$; deflate by US CPI as sensitivity.

## 4. Method/model implementation steps
1. Descriptive table: sector share, CAGR, standard deviation of growth, coefficient of variation by FY2010-11 to FY2023-24 (match the paper's window) and extended.
2. Trend analysis: log-linear trend regressions (ln X_t = a + b t) per sector with HAC SE; HP/Hodrick or STL trend plots.
3. Correlation: Pearson (and Spearman) matrix between sector growth rates and GDP growth/exchange rate; test significance with caution for small T.
4. Regression: sector export growth on GDP growth and exchange rate, plus shock dummies (OLS with HAC SE, or panel with sector FE); label clearly as an exploratory extension, not replication.
5. Resilience metrics: peak-to-trough drop, months to recover to pre-shock level (from monthly series), volatility ratio relative to RMG.
6. Output: shortlist of non-RMG sectors/HS4 with growth and moderate volatility for the forecasting pipeline.

## 5. Validation design
- Data validation: compare EPB-derived sector totals and RMG share (>80%) with the paper and BB/EPB totals; tolerance e.g. 5%.
- Statistical checks: stationarity of growth series, Durbin-Watson, robust SE; avoid over-interpretation with T=14-16.
- No forecasting target; if used for sector selection, evaluate shortlist by downstream rolling-origin forecast accuracy.

## 6. Libraries/tools
- Python: pandas, numpy, statsmodels (OLS-HAC), scipy.stats, matplotlib/seaborn. R: tidyverse, sandwich, lmtest.

## 7. Risks and data limitations
- Paper is descriptive and low-visibility; inference on 15 annual points is weak.
- Sector definitions (e.g. jute goods, leather incl. footwear) ambiguous; HS mapping mismatch alters shares.
- Source data unknown; mismatches with EPB categories possible.
- Results not forecast-oriented; contribution is context and screening only.

## 8. Effort estimate and deliverables
- 2 to 4 days: sector mapping 1d; descriptive/trend/correlation 1d; resilience metrics 1d; write-up 0.5d.
- Deliverables: sector panel table, descriptive/CV/CAGR table, correlation matrix, resilience metrics, non-RMG shortlist.

## 9. What to confirm in the full text
- Data source and exact HS/sector definitions for the six sectors; units (US$ or Tk).
- Regression specification (dependent/independent variables, sample) and results.
- How "resilience" is defined or measured.
- Reported shares/growth rates to validate EPB-derived numbers.
- Indexing status (Q4/unindexed unverified).
