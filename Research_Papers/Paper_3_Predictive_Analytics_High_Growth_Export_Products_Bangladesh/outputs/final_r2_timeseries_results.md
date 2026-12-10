# Stage R2: classical time-series baselines (group B)

Source: Kaggle live session, 2026-12-10, `code/kaggle/nb19_r2_timeseries.py` (372 s). File on Kaggle: `r2_timeseries_runs.csv`. Numbers read from the notebook output; not a saved version.

Method: for each eligible product (same products and test origins 2017 to 2023 as R1), the product's own history up to the origin is converted to log value (values below 1 set to 1, series start at the first positive year). Each model forecasts two years ahead; the forecast average yearly log growth is the ranking score. The score is evaluated against the same high-growth label as the machine-learning models (lift = PR-AUC / prevalence, AUC, precision in the top 50 as a multiple of the base rate).

Models: naive drift over the whole history; drift over the last 3 years; damped-trend exponential smoothing (ETS, fitted per series); ARIMA(1,1,0) with drift. 6,306 product-origin series; no fit failed (0 failures for ETS and ARIMA).

## Result (mean over 7 test origins)

| Model | Lift | AUC | Top-50 precision (x base rate) | Share of series with no score |
|---|---|---|---|---|
| Damped ETS | 1.042 | 0.520 | 0.819 | 0.000 |
| Drift, last 3 years | 1.003 | 0.474 | 0.985 | 0.017 |
| ARIMA(1,1,0) with drift | 0.985 | 0.483 | 0.843 | 0.000 |
| Drift, whole history | 0.965 | 0.467 | 0.876 | 0.007 |

Lift by origin:

| Origin | ARIMA | Drift 3 | Drift all | ETS damped |
|---|---|---|---|---|
| 2017 | 1.09 | 1.09 | 1.05 | 1.07 |
| 2018 | 1.08 | 1.32 | 1.10 | 1.12 |
| 2019 | 0.92 | 0.91 | 0.89 | 0.98 |
| 2020 | 0.86 | 0.78 | 0.84 | 1.04 |
| 2021 | 0.87 | 0.91 | 0.85 | 0.90 |
| 2022 | 0.99 | 1.12 | 0.96 | 0.99 |
| 2023 | 1.07 | 0.91 | 1.07 | 1.18 |

## Reading

- None of the classical models is distinguishable from chance. Lifts are 0.97 to 1.04 against a no-skill level of about 1.03; AUC is 0.47 to 0.52; precision in the top 50 is below the base rate (0.82 to 0.99). Damped ETS is nominally the best (1.042), and it is still far below ridge and CatBoost (1.16).
- This agrees with the rule results (last-year growth 1.008, 3-year CAGR 0.985): extending a product's own trend does not identify the products that will grow at 20% a year or more over the next two years. What the machine-learning models add comes from cross-product information (market structure, peers, size, chapter).
- No significance test was run for R2; the results are given as a baseline and the differences between the four are within noise (single-origin lifts vary from 0.78 to 1.32).
- Limits: models were fitted with default settings per series (ARIMA order fixed at (1,1,0), no order selection); with 4 to 14 yearly points per series, richer orders would be unreliable. Group B therefore stays a baseline family.
