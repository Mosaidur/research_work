# Implementation plan: Rahman, Murad, Wang (2023) - Exchange rate asymmetry and bilateral trade, BCIM-EC (N-ARDL)

**Access basis: ABSTRACT + INTRODUCTION EXCERPTS ONLY.** Known: nonlinear ARDL with positive/negative partial sums of the exchange rate, bilateral export/import demand functions for China, India, Myanmar, income elasticities. Unknown [FT]: frequency, sample period, variable definitions, lag selection, test statistics, estimates, diagnostics.

## 1. Goal
(a) Estimate asymmetric exchange-rate effects on Bangladesh exports to top destinations via NARDL as an explanatory benchmark; (b) turn the partial-sum terms into features for ML forecasts of EPB country-wise exports.

## 2. Data required and EPB mapping
- Dependent: bilateral export value (EPB US$, country-wise), annual FY and, where feasible, monthly/quarterly (fiscal-month) series for top 10 destinations incl. China, India, Myanmar for the BCIM comparison.
- Regressors (external): bilateral real exchange rate BDT per partner currency (Bangladesh Bank, IMF IFS, CPIs), partner real GDP or industrial production (income demand), optional relative prices.
- HS level: aggregate by country first; optionally HS2 for RMG vs non-RMG split.

## 3. Preprocessing specific to this method
1. Log of exports, REER/bilateral RER, partner GDP.
2. Unit-root tests (ADF, KPSS, Zivot-Andrews): NARDL requires I(0)/I(1) mix, no I(2).
3. Partial sums: POS_t = sum max(dlnER_i,0), NEG_t = sum min(dlnER_i,0).
4. Quarterly aggregation if GDP monthly is unavailable; seasonal dummies.
5. Handle devaluation/regime breaks as dummies.

## 4. Method steps
1. For each destination, estimate linear ARDL then NARDL: dln X_t = const + rho ln X_{t-1} + theta+ POS_{t-1} + theta- NEG_{t-1} + phi ln Y_{t-1} + sum of lagged differences + e_t. Choose lags by AIC/BIC.
2. Bounds test for cointegration (Pesaran-Shin-Smith with NARDL critical values/Wald F).
3. Wald tests for long-run symmetry (theta+ = theta-) and short-run symmetry; compute dynamic multipliers with bootstrapped confidence bands.
4. Diagnostics: serial correlation (Breusch-Godfrey), heteroskedasticity, Ramsey RESET, CUSUM/CUSUMSQ.
5. ML augmentation: add POS/NEG partial sums, lags of dlnER, and income terms to LightGBM/LSTM/SARIMAX; compare with versions using symmetric ER.
6. Baselines: ARIMA/ETS, symmetric ARDL, ML without ER, ML with symmetric ER.
7. Tuning: ARDL max lag (1-4), threshold-based partial sums (zero vs small threshold), ML hyperparameters.

## 5. Training/validation design
- Econometric: full-sample estimates plus recursive/rolling-window stability of coefficients.
- Forecasting: rolling origin; forecast ER assumed unknown ex ante -> use lagged ER or scenario/forecast values.
- Metrics: coefficient significance and symmetry tests; MASE/RMSE improvement and DM tests for ML augmentation.

## 6. Libraries
statsmodels (ARDL, UECM, Wald tests), arch/ruptures (breaks), pandas, scikit-learn, lightgbm, matplotlib. No standard Python NARDL package; implement partial sums manually (R nardl package for cross-check).

## 7. Risks and limitations
- Short annual samples (~15 FY) are too small for NARDL with many terms; need quarterly/monthly data, which also requires monthly partner GDP proxies.
- US$-denominated EPB values can mask price effects of BDT changes.
- Managed BDT regime with step devaluations, 2022-24 reserve crisis.
- ER endogeneity and omitted price/quantity effects; asymmetry may be spurious with breaks.

## 8. Effort and deliverables
- ~7-9 days: data build (3), NARDL per destination (2), diagnostics/multipliers (1), ML augmentation (2), buffer (1).
- Deliverables: bilateral ER dataset, NARDL result table per destination, asymmetry-feature ablation table.

## 9. Confirm in the full text
- Data frequency, sample span, variable construction (RER vs nominal), trade-weight choices.
- Lag selection, bounds test critical values and reported symmetry test results.
- Estimated elasticities and whether asymmetry was found, to set expectations.
- Any breaks/dummies used and the robustness checks.
