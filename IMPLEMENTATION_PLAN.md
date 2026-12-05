# Implementation Plan

## 1. Dataset (raw): EPB Country-Wise Export Goods
Location: `data/raw/` (copied from `04_Country_Wise_Export_Goods`).

### Profile (checked in this session)
- 230 files (131 `.xls`, 98 `.xlsx`, 1 `.jpg` screenshot), about 421 MB.
- Files are cumulative fiscal-year reports (July-start): e.g. `2015-16_..._(July-March)_r136_03_...`. Coverage FY2010-11 to FY2026-27 (partial years). Period names are in Bengali (জুলাই, আগস্ট, ...) with a few English ones.
- Suffix `_rNN_` = report id; `_01`..`_06` = split parts of the same period/report (so one period can span several files).
- Inspected `.xlsx` workbook: sheets `Country Details`, `Country Summary`, `2 Digit`, `4 Digit`, `6 Digit`, `8 Digit`. "Country Details" is a hierarchical, indented-by-row listing: country row (e.g. `AE: UNITED ARAB EMIRATES`, value in US$) followed by HS chapter (2-digit) -> heading (4) -> subheading (6) -> tariff line (8) with US$ values.
- Not yet inspected: older `.xls` (binary OLE) files; structure may differ. No Python is installed on this machine, so profiling used PowerShell only. **Next action: install Python (pandas, xlrd, openpyxl) and profile all files.**

### Known data risks
- Cumulative periods (Jul-Aug, Jul-Sep ...) => monthly values must be obtained by differencing consecutive cumulative reports; revised later releases may produce negatives.
- Mixed file formats, Bengali period labels with spelling variants (ফ্রেবুয়ারি / ফেব্রুয়ারি, জানুয়ারী / জানুয়ারি, stray `্`).
- Hierarchy encoded in rows, not columns; needs parsing by code length.
- HS revisions (HS2012/2017/2022) and unit/value changes across years.
- Multi-part files (`_01.._06`) and a duplicate/unrelated `.jpg`.
- Repository size (421 MB) is below GitHub's 100 MB/file limit but large; consider Git LFS or keeping only processed parquet in git later.

## 2. Preprocessing pipeline
1. **Inventory**: parse filename -> fiscal year, cutoff month (map Bengali/English month names), report id, part no.
2. **Parse** each workbook: iterate rows; detect code via regex `^([A-Z]{2}|\d{2,8}):`; country rows (alpha-2) start a block; digit codes give HS level by length. Output long table: `fiscal_year, cutoff_month, country_iso2, country_name, hs_code, hs_level, description, value_usd, source_file`.
3. **Validate**: sum of children vs parent (HS2 sum = country total); country totals vs "Country Summary" sheet; drop duplicates across parts.
4. **De-cumulate**: monthly_value = cum(month m) - cum(month m-1) within fiscal year; flag negatives (revisions).
5. **Harmonize**: country names/ISO codes; HS version concordance (HS2012->HS2022) at HS6; keep HS2/HS4/HS6 aggregates.
6. **Clean**: missing months, outliers (COVID-19 2020 shock, Jul-Aug 2024 disruption), zero-vs-missing; log1p transform; optional inflation/exchange-rate adjustment.
7. **Feature engineering**: lags, rolling means, seasonality (fiscal-month), RMG share, partner concentration (HHI), growth rates; optional external covariates (partner GDP, BDT/USD, distance, trade agreements, LDC-graduation dummy, EU GSP/EBA status).
8. **Split**: time-based (rolling-origin / expanding window), never random; hold out the latest fiscal year.
9. **Store**: `data/processed/export_long.parquet` plus data dictionary.

## 3. Gaps identified (to be confirmed against the literature in `papers/INDEX.md`)
- Prior Bangladesh work mostly forecasts *aggregate* exports or RMG as a single series (ARIMA/ETS/LSTM/Prophet type studies); few use **country x HS-product panels**.
- Global trade-flow ML work (random forest, GNN, LSTM) uses UN Comtrade/OEC, not Bangladesh's EPB national release.
- Little work on **cumulative-release de-cumulation** and nowcasting within the fiscal year.
- Little on **LDC graduation (2026)** scenario analysis and market diversification at destination level.
- Limited reproducible open pipelines / benchmarks for EPB data.

## 4. Possible contributions
- A cleaned, documented country x HS panel of Bangladesh exports (FY2010-11 onward) with reproducible preprocessing code.
- Benchmark of statistical (ARIMA/ETS), ML (gradient boosting, random forest) and DL (LSTM/Temporal models) on hierarchical forecasts, with hierarchical reconciliation (country -> HS2 -> HS6).
- In-year nowcasting from partial-fiscal-year cumulative releases.
- Destination-market diversification / concentration analysis and risk scoring.
- Scenario analysis for LDC graduation and shocks.

## 5. Novelty (defensible angles)
- Unique national dataset, multi-level hierarchy (country, HS2-HS8) rarely used for Bangladesh.
- Hierarchical + intermittent-demand handling for sparse HS6 lines.
- Nowcasting using cumulative releases (a real operational constraint).
- Explainability (SHAP) tied to policy variables.

## 6. Modelling and evaluation plan
- Baselines: seasonal naive, ARIMA/SARIMA, ETS. ML: LightGBM/XGBoost, random forest. DL: LSTM/GRU, one global model across series.
- Metrics: MAPE/sMAPE (careful with zeros), RMSE, MASE, WAPE; Diebold-Mariano test; rolling-origin CV.
- Ablations: with/without external covariates; hierarchy reconciliation on/off.
- Specific choices to be refined once the literature table (`papers/INDEX.md`) is complete.

## 7. Milestones
1. Install Python, profile all files. 2. Build parser and long table. 3. Validate/de-cumulate. 4. Baselines. 5. ML/DL models. 6. Writing, using paper notes in `papers/`.

## 8. Literature-based findings (70 papers, see papers/INDEX.md)
**Confidence note:** most papers were read at abstract level only; quartiles are unverified. Treat this as a first synthesis to confirm by full-text reading.

- Only one Bangladesh-specific ML/DL export forecast was found (Akhter et al., Heliyon 2024: NARDL + Prophet/LSTM on *total* exports). Other Bangladesh export work is statistical (ARIMA/ETS, SARIMA, VECM/ARDL, gravity) or descriptive, mostly on RMG or aggregates.
- Methods transferable from elsewhere: GNN and random-forest trade-flow prediction (UN Comtrade), temporal fusion transformer for trade flows, hybrid ARIMAX-NN, Bayesian/hierarchical forecast reconciliation (Eckert et al. on Swiss exports; Athanasopoulos review), intermittent-demand deep renewal models (Turkmen et al.), PatchTST/Informer/TimesFM/Chronos as DL and foundation-model baselines, and nowcasting of trade (Chinn et al.).
- **Gap confirmed in this collection:** no paper found that forecasts Bangladesh exports at country x HS level, uses EPB cumulative releases, applies hierarchical reconciliation to Bangladesh exports, or benchmarks foundation models on them. The search was limited (web search only, no Scholar), so absence should be re-checked before claiming novelty.
- Policy context to model as covariates/scenarios: LDC graduation (Raihan; Rahman and Strutt), non-tariff measures (Rahman 2023), diversification (Razzaque ADB 2024; Ginting 2025), COVID shock (Banik 2023; Paul 2021).
- Coverage limits: no 2026 papers on forecasting; few full texts; Q3/Q4 and conference counts are low.
