# Implementation plan: Khuky (2023), moderating role of labour productivity between RMG exports and growth (ARDL)

**Evidence status: ABSTRACT-ONLY access** (RePEc). Known: ARDL (bounds testing likely, not explicit); annual 1983-2019; long-run positive relation among RMG exports, labour productivity and growth; weak productivity trend as constraint. Unknown: interaction construction, lag order, tests, data sources. Items marked [FULL-TEXT] need confirmation. Macro growth-oriented paper; usable here mainly as a classic baseline and a source of supply-side covariates.

## 1. Goal of adapting this paper
- Use ARDL with a productivity moderator as a classic baseline for aggregate RMG exports, and test whether supply-side variables (labour productivity) improve disaggregated forecasts.
- Provide supply-side covariates (productivity, wages) as ML features.

## 2. Data required and mapping to EPB fields
- EPB: RMG exports (HS61+62+63) by FY, US$; total exports as comparator.
- External annual: GDP growth/level (WDI/BBS), labour productivity (output per worker; ILO/WDI), RMG employment and wages (BGMEA/BBS), possibly REER.
- Coverage conflict: EPB starts FY2010-11 (about 16 FYs), whereas the paper uses 37 annual observations; replication needs external long RMG series (BGMEA/Bangladesh Bank).

## 3. Preprocessing specific to this method
1. Aggregate EPB to FY series for RMG; align fiscal year to productivity/GDP (FY or calendar mapping).
2. Log-transform variables; construct interaction term ln(RMG) x ln(productivity) (moderation) with mean-centering to reduce collinearity.
3. Unit-root tests (ADF/PP/KPSS, Zivot-Andrews) to confirm I(0)/I(1) only.
4. Build a long external annual series (1983-2023) for replication, separately from the EPB-only series.

## 4. Method/model implementation steps
1. Specify ARDL(p, q1, q2, q3) for ln GDP (growth) on ln RMG, ln productivity, and the interaction; select lags by AIC/SBC (max 2 for small annual sample).
2. Bounds F-test; if cointegrated, estimate long-run coefficients and ECM; compute moderated marginal effect d lnGDP/d lnRMG = b1 + b3 ln prod with delta-method CI.
3. Forecasting variant: ARDL for RMG exports with productivity and GDP as regressors; produce 1-5-year-ahead forecasts under scenario paths.
4. Compare to ETS/ARIMA (see Q4 Ali paper plan) and to ML with productivity features at monthly/HS level using annual features carried forward.
5. Optional robustness: FMOLS/DOLS or CCR long-run estimators for small samples.

## 5. Validation design
- Diagnostics: Breusch-Godfrey, ARCH, Jarque-Bera, RESET, CUSUM/CUSUMSQ; stability.
- Out-of-sample: expanding-window 1-step annual forecasts for the last 4-5 FYs; MAPE/RMSE/MASE; DM test with HLN small-sample correction.
- Sensitivity to lag orders and break dummies (global crisis 2009, COVID).

## 6. Libraries/tools
- Python: statsmodels (ARDL, UECM), arch, pandas. R: ARDL, dLagM, urca, nardl, forecast.

## 7. Risks and data limitations
- Annual aggregate; very small samples (EPB-only) invalidate bounds-test inference; heavy reliance on external long series.
- Labour productivity data quality and revisions in Bangladesh; possible mismeasurement of moderator.
- Causal interpretation (moderation) is out of scope for forecasting and offers little novelty at HS/country level.

## 8. Effort estimate and deliverables
- 3 to 5 days: external series 1-2d; ARDL estimation 1d; forecast comparison 1d; write-up 0.5-1d.
- Deliverables: annual dataset with productivity, ARDL/ECM tables, moderated-effect plot, baseline forecast comparison.

## 9. What to confirm in the full text
- Dependent variable (GDP vs RMG exports) and the exact moderation specification.
- Whether bounds testing was used, lag order and tests reported.
- Data sources for labour productivity and RMG exports; units and deflators.
- Key coefficients and diagnostics for comparison.
- Scimago quartile (Q3 claimed).
