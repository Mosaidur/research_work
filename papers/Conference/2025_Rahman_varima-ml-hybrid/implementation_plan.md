# Implementation plan: VARIMA + ML residual hybrid (Rahman et al., IEOM 2025) on EPB exports

**Access basis: ABSTRACT ONLY.** Known: two-stage hybrid; VARIMA captures linear dependence/seasonality; ML models fitted on VARIMA residuals for nonlinear structure; exogenous variables (year, month, promotions, weather, pricing, sales policies, Eid/festival effects); Bangladeshi electronics sales data; claimed superiority over standalone models. The ML algorithms, VARIMA orders, data size, split and metrics are not stated: [CONFIRM]. Our ML residual learners (XGBoost/LSTM) come from paper_info's suggestions, not from the paper.

## 1. Goal
Forecast the vector of monthly exports to the top destinations (EU/US/UK/other) with a linear multivariate model plus ML correction of its residuals, and compare with univariate ARIMA/ETS, direct multivariate ML/DL and a global LightGBM.

## 2. Data required and EPB mapping
- Endogenous vector: monthly `value_usd` for K = 5-10 destinations or country groups (US, Germany, UK, France, Spain, Italy, Netherlands, Canada, Japan, India) or K HS2 chapters for one market; data FY2010-11 onward.
- Exogenous: fiscal-month/calendar-month dummies, Eid-ul-Fitr/Adha month flags (lunar calendar mapping), shock dummies (COVID, 2024 unrest), optional USD/BDT, partner demand proxies.
- Keep K small relative to ~190 observations to keep VARIMA estimable.

## 3. Preprocessing specific to this method
1. De-cumulate; repair negatives; log1p to stabilise variance.
2. Stationarity: ADF/KPSS per series; difference (d=1 and/or seasonal D=1) as needed; Johansen test to consider VECM when series cointegrate.
3. Group series by co-movement (correlation clusters) to choose the vector; EU states may be aggregated to reduce K.
4. Build exogenous calendar matrix (month dummies, Eid flags, shock dummies) aligned to forecast horizon (known in advance).
5. Residual dataset: out-of-sample or cross-fitted VARIMA residuals (use rolling re-fits to avoid in-sample residual shrinkage).

## 4. Method implementation steps
1. Baselines: seasonal naive, per-series ARIMA/ETS, VAR (BIC-selected lag up to 12), VARMAX/VARIMA with seasonal dummies.
2. Stage 1: fit VAR/VARMAX with exogenous matrix on training window; produce h-step forecasts.
3. Stage 2: train ML on stage-1 residuals using features: lagged residuals, calendar, exogenous, other series' residuals. Candidates: XGBoost/LightGBM (depth 3-6, 200-500 trees, lr 0.05), small LSTM/GRU (hidden 32-64), ridge as a control. One model per series or multi-output.
4. Final forecast = VARIMA forecast + ML residual forecast (additive on log scale), back-transform.
5. Ablations: hybrid vs VARIMA alone; with/without Eid and shock exogenous; direct multivariate LSTM; per-series hybrid ARIMA+ML.
6. Residual diagnostics to confirm remaining nonlinearity (BDS test) before stage 2.
7. Optional: reconcile country forecasts to the total with bottom-up/MinT.

## 5. Validation design
- Rolling origin with annual steps (origins FY2018-19 to FY2023-24), 12-month horizon, refitting at each origin; last 2-3 FYs held out as final test.
- Metrics: RMSE, MAE, MASE, WAPE per country and aggregate; multivariate: scaled log determinant optional.
- Diebold-Mariano (hybrid vs VARIMA vs ARIMA); residual autocorrelation tests.

## 6. Libraries/tools
Python statsmodels (VAR, VARMAX, SARIMAX, Johansen), `darts` (VARIMA-like models) optional, XGBoost/LightGBM, PyTorch, `hijri-converter` for Eid dates, pandas.

## 7. Risks and limitations
- Parameter explosion in VARIMA with K large and short samples; use sparse/regularised VAR or small K.
- Training residuals are in-sample; ML on them can overfit and produce no out-of-sample gain.
- Eid dates shift ~11 days per year across fiscal months; export timing differs from domestic sales seasonality.
- Intermittent HS-level series are unsuitable for the vector model; restrict to dense aggregates.
- The paper's domain (domestic electronics sales) differs from exports.

## 8. Effort estimate and deliverables
~8-10 days: data/stationarity work 2, VAR/VARIMA 2, residual ML + tuning 3, ablations/write-up 2.
Deliverables: country-vector forecasts, hybrid-vs-baseline tables, ablation results, Eid-effect analysis.

## 9. Confirm in the full text
- Which ML models are applied to residuals and their tuning; VARIMA order selection and software.
- Dataset size, split, forecast horizon, metrics and numeric gains.
- How exogenous variables enter (stage 1, stage 2 or both) and whether residuals are in-sample.
- Evidence of statistical testing and any limitations the authors state.
