# Implementation plan

## Goal
Replicate the N-BEATS + LightGBM + top-down alignment pipeline on EPB exports. Abstract-only basis; alignment details to be taken from the full text.

## Data mapping to EPB
- M5 bottom (item-store) -> EPB (HS6, country) monthly USD value.
- M5 upper levels (department, category, store, state, total) -> HS4, chapter, section, region, total.

## Preprocessing
1. Monthly panel FY2010-FY2026; HS concordance; log1p transform.
2. Intermittency classification (ADI, CV2).
3. Features: lags 1-12, rolling stats, month, FY index, destination group, product group embedding.
4. Weights by trailing export value for a WRMSSE-like score.

## Method steps
1. Fit N-BEATS (neuralforecast) on each upper level.
2. Fit global LightGBM on bottom series.
3. Align: rescale bottom forecasts so aggregates match the upper-level N-BEATS forecasts (top-down proportions from LightGBM).
4. Baselines: bottom-up LightGBM, MinT (hierarchicalforecast).
5. Evaluate per level and per intermittency class.

## Validation
Rolling-origin, 12-month horizon, last 3 FY folds; MASE, RMSE, weighted score; DM tests.

## Libraries
neuralforecast, lightgbm, hierarchicalforecast, statsforecast, pandas.

## Risks
- Much sparser bottom level than M5; alignment may inflate noise.
- Few years of monthly history (about 16 FY) limits N-BEATS.

## Effort
About 2 weeks.

## What to confirm in full text
Alignment equation; N-BEATS input window and ensemble; LightGBM features and loss (Tweedie?); reported metrics and gains over baselines; code availability.
