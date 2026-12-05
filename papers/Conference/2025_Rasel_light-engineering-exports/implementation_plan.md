# Implementation plan: Light engineering sector exports analysis (Rasel and Acharjee, IEOM 2025) on EPB exports

**Access basis: ABSTRACT/INTRO SNIPPETS ONLY (PDF not extractable).** Known: descriptive analysis of Bangladesh light engineering export items, volume and growth rate over a multi-year period. The data source (likely EPB, unverified), period, HS grouping, growth formula and findings are not stated: [CONFIRM]. There is no forecasting model, so this plan covers a replicable descriptive/EDA module and a forecasting extension of our own design.

## 1. Goal
(a) Reproduce its tabulation of export items, volume and growth for the light-engineering sector from EPB data as an EDA module; (b) extend to destination-wise forecasts for non-RMG items, and add diversification indicators (HHI, RCA-style shares) as in paper_info's novelty angles.

## 2. Data required and EPB mapping
- Sector definition via HS: paper_info suggests chapters 72-73, 83-87 (iron/steel articles, base-metal items, machinery, electrical, vehicles/bicycles); final item list to be aligned with the paper's definition [CONFIRM] (e.g. bicycles 8712, electrical appliances 85xx, motorcycles/parts 8711/8714).
- Levels: HS2 for overview; HS4/HS6 for item tables; `country_iso2` for destination; fiscal-year and monthly `value_usd`.
- "Volume" in the paper may be quantity; EPB value is in US$ only here, so volume = value unless quantity columns exist [CONFIRM].
- Optional: world export totals (UN Comtrade) for RCA.

## 3. Preprocessing specific to this method
1. Define light-engineering HS list (config file) and filter the long table; harmonise HS versions at HS6.
2. De-cumulate monthly values, then aggregate to fiscal years using complete FYs only (partial FY2026-27 excluded or annualised separately).
3. Compute growth: YoY % and CAGR (point-to-point and log-linear), with base-year handling.
4. For forecasting: monthly series per HS4 group and per top destination; flag intermittent series (ADI/CV2), keep zeros.
5. Diversification metrics: HHI over destinations and over products per FY.

## 4. Implementation steps
1. EDA replica: tables of top items, value by FY, share of total exports, YoY growth, CAGR; plots by item and destination.
2. Concentration analysis: destination HHI, top-5 share, entry/exit of markets, product-count trend.
3. Forecasting extension (our addition): baselines naive/seasonal naive, ETS, SARIMA for dense item series; Croston/SBA/TSB for intermittent ones; LightGBM global with lags and HS/country categoricals; optional foundation-model zero-shot (Chronos/TimesFM).
4. Hierarchy: item -> destination -> sector total; reconcile with bottom-up/MinT.
5. Opportunity ranking: combine forecast growth, market concentration and RCA to list diversification candidates (descriptive, not causal).

## 5. Validation design
- EDA has no validation; cross-check totals against EPB sector totals and against the paper's published figures once confirmed.
- Forecast: rolling origin at annual steps, 12-month horizon (annual aggregates also), last 2-3 FYs as test.
- Metrics: MASE, WAPE, RMSE; for intermittent series MASE/RMSSE and bias; DM tests versus seasonal naive.

## 6. Libraries/tools
pandas, matplotlib/plotly, statsforecast (ETS, ARIMA, Croston, TSB), LightGBM, `hierarchicalforecast`, optional `chronos-forecasting`; Excel export of tables.

## 7. Risks and limitations
- Sector HS definition ambiguity: results depend on item list; mismatch with the paper prevents direct comparison.
- Small flows and zero-heavy series at HS6; growth rates explode from small bases.
- HS revisions reshuffle codes (e.g. HS2017/2022), distorting growth.
- Paper cited as weak/descriptive; avoid over-claiming from it.

## 8. Effort estimate and deliverables
~5-7 days: sector definition/filtering 1, EDA tables and concentration metrics 2, forecasting extension 2-3, write-up 1.
Deliverables: sector HS mapping file, descriptive tables/figures, HHI/diversification series, destination-level forecasts for light engineering.

## 9. Confirm in the full text
- Data source, period covered, HS or product list defining light engineering, and units (US$ vs quantity).
- Growth-rate formula (YoY vs CAGR) and main reported figures for validation of our replica.
- Whether any projections or policy recommendations are given.
- Which markets/destinations are discussed.
