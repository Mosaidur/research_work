# Implementation plan

## Goal
Reproduce and then upgrade the ARIMA / exponential-smoothing export forecasts of Roy et al. (2022) on the full EPB FY2010-2026 data, with proper out-of-sample evaluation.

## Data mapping to EPB
- Paper: quarterly EPB export values for woven, knit, other made-up textiles (HS 2-digit), summed over top-10 destinations, 2011-2019.
- Ours: EPB records (fiscal year / month, country, HS code, USD value, quantity). Map HS 62 -> woven, HS 61 -> knit, HS 63 -> made-up textiles; sum over the top-10 destinations of each year to mimic the paper; then expand to every country and HS-4/6.
- Imports (Bangladesh Bank) are out of scope unless supplied separately.

## Preprocessing
1. Convert FY (July-June) to calendar quarters; keep an FY index.
2. Harmonise HS revisions (HS2012/2017/2022 concordance) and country names.
3. Handle zeros and missing months (mark as intermittent, do not interpolate silently).
4. Optional log transform; record units (USD million).

## Method steps
1. Build the aggregated top-10-destination quarterly series for HS 61/62/63.
2. ADF, PP, KPSS tests; choose d.
3. Fit ARIMA (grid or auto), Holt-Winters no-seasonal, SES, Holt double exponential.
4. Rolling-origin evaluation: expanding window, horizons 1, 4, 8 quarters.
5. Add benchmarks: seasonal naive, ETS, LightGBM with lags, one global NN.
6. Repeat per country and per HS-4 group; summarise by MASE.
7. Compare the 2020 forecast made with data up to 2019 against realised EPB values.

## Validation
Rolling-origin CV; MASE and RMSE; Diebold-Mariano tests; separate pre-COVID, COVID and post-COVID test blocks.

## Libraries
pandas, statsmodels (ARIMA, ExponentialSmoothing, ADF/KPSS), pmdarima or statsforecast, lightgbm, scikit-learn, matplotlib.

## Risks
- Short windows and structural breaks make ARIMA unstable.
- HS code revisions and EPB country-label inconsistencies.
- Paper's exact specifications (orders chosen) may not be reported fully.

## Effort
Reproduction: about 2-3 days; extension to country/HS level: about 1 week.

## What to confirm in full text
Full text was read in this extraction, but re-check: ARIMA orders chosen per series, any accuracy metric used, exact journal title/DOI, and how "top-10 destinations" were selected (fixed vs yearly).
