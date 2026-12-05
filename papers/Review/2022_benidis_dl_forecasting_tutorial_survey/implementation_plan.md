# Implementation plan: Benidis et al. (2022), Deep Learning for Time Series Forecasting: Tutorial and Literature Survey

**Basis: ABSTRACT-ONLY access** (paper_info.md: "Abstract only; full text not read"). Taxonomy, model list and recommendations are not known; steps that depend on them are flagged [FULL-TEXT]. Nothing below asserts what the survey contains beyond: DL is often the method of choice (M4/M5), building blocks are explained, recent literature is surveyed.

## 1. Goal of using this item in our study
- Justify using global (cross-series) deep models on the EPB country x HS panel and select building blocks (encoders, output distributions, covariate handling) for our DL baselines.
- Use as the methodological citation for the DL arm of the benchmark and for the related-work section.
- Use its (to be confirmed) taxonomy as a checklist to ensure our model set covers the main families, including probabilistic outputs.

## 2. Data required & mapping to EPB fields
- Target: monthly export value (USD), de-cumulated from cumulative reports, per series.
- Series keys: country (ISO code from "AE: UNITED ARAB EMIRATES" rows) x HS2 / HS4 (HS6 only for top products); time index = fiscal month (July start), FY2010-11 to latest.
- Static covariates: country id, HS chapter id, RMG flag (HS 61/62 vs other). Dynamic covariates (optional): BDT/USD, partner GDP, COVID and LDC dummies (external sources, not in EPB).
- Aggregation levels: total, per country, per HS2, country x HS2 (the panel to which global models apply).

## 3. Preprocessing specific to the method
- Global DL models need many comparable series: filter to series with at least N non-zero months (choose N after profiling, e.g. 36); keep short/sparse ones for a separate intermittent track.
- log1p transform and per-series scaling (mean/std or max) inverted at prediction time; zero-vs-missing explicit (zero if a country-HS pair absent in a published month).
- Build windows (context length 12-24 months, horizon 1-12) with fiscal-month and year features; no random splitting.
- Handle negatives from de-cumulation by clipping with a flag column; record how many series are affected.

## 4. Implementation steps
1. Finish EPB de-cumulation and the long parquet (per IMPLEMENTATION_PLAN.md).
2. Read the survey [FULL-TEXT] and extract: building-block list, global vs local discussion, probabilistic output options; turn it into a model checklist (table in repo docs).
3. Implement classical baselines: naive, seasonal naive, ETS, ARIMA (per series) for comparison.
4. Implement a GBM global baseline on lag features (non-DL reference).
5. Implement 2-3 deep global models representative of survey building blocks (e.g. DeepAR-style RNN, a feed-forward/MLP model, a temporal-convolution or Transformer model) with covariates.
6. Add probabilistic output (quantiles or parametric distribution) and evaluate calibration.
7. Run the same rolling-origin protocol for all models; store forecasts in one tidy table.
8. Compare global vs per-series training on homogeneous vs heterogeneous series groups.
9. Write the methodology paragraph citing the survey for model-family justification.

## 5. Validation design
- Rolling-origin, expanding window, last 2-3 fiscal years held out; horizons 1, 3, 6, 12 months.
- Metrics: MASE (scale-free, handles level differences), sMAPE only where non-zero, RMSE on log scale, WAPE for aggregates; CRPS or pinball loss for probabilistic models.
- Report by country, by HS chapter, and by series length/sparsity bucket; include a separate row for pandemic-affected windows.
- Diebold-Mariano or Model Confidence Set against seasonal naive.

## 6. Libraries/tools
Python 3.11; pandas, pyarrow; statsmodels / statsforecast (baselines); lightgbm; GluonTS or Darts or NeuralForecast (DL models); PyTorch; scikit-learn; matplotlib. (Library choice is ours, not from the survey.)

## 7. Risks & data limitations
- Short history (about 15 years, monthly) is small for DL; overfitting risk; DL may not beat seasonal naive.
- Structural breaks (COVID, LDC graduation, 2024 disruption) violate stationarity.
- Many sparse HS6 series; intermittent demand needs different treatment.
- De-cumulation noise propagates to targets; HS revision breaks.
- The survey is general-purpose (per paper_info) and gives no trade-specific guidance; do not over-attribute design choices to it.

## 8. Effort estimate & deliverables
- Reading and checklist: 1 day. Baselines: 2 days. GBM: 1 day. DL models with tuning: 5-6 days. Probabilistic evaluation: 2 days. Write-up: 1 day. Total about 12-13 days (dependent on the panel being ready).
- Deliverables: model checklist table, forecast table for all models, metric tables by country/HS, 1-2 related-work paragraphs.

## 9. What to confirm in the full text
- The actual taxonomy of building blocks and the section on global vs local models.
- Guidance on short/sparse series, covariates, and probabilistic outputs.
- Which competitions/benchmarks are cited and whether any caveats on DL versus simple methods are stated.
- Page/section references for citations; journal quartile (flagged "verify").
