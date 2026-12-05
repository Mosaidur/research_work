# Implementation plan

## Goal
Test hierarchy-aware global training (sparse hierarchical loss) versus classical reconciliation on EPB country x HS exports. Abstract-only basis: loss details must come from the full text.

## Data mapping to EPB
- Bottom level: (country, HS6 or HS8 product) monthly export value in USD from EPB FY2010-FY2026.
- Upper levels: HS4, chapter, section, country region, total.
- Mapping to paper's M5: item-store -> product-country; department/category -> HS chapter/section; state/store -> region/country.

## Preprocessing
1. Build monthly panel; fill missing months as zero only where EPB reports no trade.
2. HS concordance across revisions; log1p scaling or per-series scaling.
3. Create calendar, fiscal-year and Eid/season features; lags and rolling means.
4. Generate the sparse summing matrix.

## Method steps
1. Baseline LightGBM with MSE on bottom series.
2. Same model with sparse hierarchical loss (custom objective or PyTorch).
3. Baselines: statsforecast ETS + MinT, bottom-up, top-down.
4. Temporal aggregation variant.
5. Compare per-level metrics and coherence residual.

## Validation
Rolling-origin with 12-month horizons from FY2019 onward; MASE, RMSE per level; Diebold-Mariano.

## Libraries
lightgbm or pytorch, statsforecast, hierarchicalforecast, pandas, scipy.sparse.

## Risks
- Highly sparse HS6 x country series; many zeros.
- Custom LightGBM objective needs gradient/hessian derivation.
- Memory for large summing matrices.

## Effort
About 2 weeks.

## What to confirm in full text
Exact loss formula; whether LightGBM was used on M5; hyperparameters; temporal-hierarchy handling; evaluation metrics; code availability.
