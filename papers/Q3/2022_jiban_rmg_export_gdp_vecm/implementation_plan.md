# Implementation plan: Jiban, Biswas & Yang (2022), RMG export earnings and economic development (Johansen/VECM)

**Evidence status: ABSTRACT-ONLY access** (search snippets; PDF not parsed). Known: annual 1990-2020 data; RMG export earnings, FDI, GDP growth; Johansen cointegration, VECM, causality; RMG -> GDP causality. Unknown: lag selection, deterministic terms, number of cointegrating vectors, variable transforms, data sources, diagnostics. Items marked [FULL-TEXT] need confirmation. Annual macro-aggregate design; we use it as an aggregate-level cointegration benchmark and covariate source.

## 1. Goal of adapting this paper
- Provide a VAR/VECM benchmark for aggregate (and RMG) exports using macro drivers (GDP, FDI), and test whether those macro variables improve forecasts versus univariate and ML models.
- Extend the long-run relation to higher frequency using EPB monthly/fiscal-year aggregates.

## 2. Data required and mapping to EPB fields
- EPB: RMG (HS61+62(+63)) and total exports value_usd by fiscal year (and monthly), aggregated across countries.
- External annual/quarterly: real GDP and growth (BBS/WDI), FDI inflows (Bangladesh Bank/UNCTAD), optionally REER, partner GDP.
- EPB coverage starts FY2010-11, so only ~16 annual points; the paper's 31 points (1990-2020) require external long series (EPB/BGMEA historical totals) to replicate [data gap].

## 3. Preprocessing specific to this method
1. Aggregate EPB to FY totals (complete FYs only) and, for a higher-frequency variant, monthly totals; GDP quarterly series via BBS or interpolation (Chow-Lin) [flag as approximate].
2. Take natural logs of RMG exports, GDP level, FDI (handle non-positive FDI).
3. Unit-root testing: ADF, PP, KPSS for each series in levels and first differences; Zivot-Andrews for structural break.
4. Seasonal handling for monthly data (seasonal dummies or X-13 adjusted).

## 4. Method/model implementation steps
1. Determine integration order I(1) for ln RMG, ln GDP, ln FDI.
2. Select VAR lag via AIC/HQ/SC (max lag adapted to small sample, <=2 for annual).
3. Johansen trace and max-eigenvalue tests (deterministic case: restricted constant); small-sample correction; determine rank r.
4. Estimate VECM(r, k-1); report normalised cointegrating vector, adjustment coefficients (alpha), short-run coefficients.
5. Granger causality (Block exogeneity Wald) and impulse responses/variance decomposition (optional).
6. Forecasting: VECM forecast for RMG exports h=1..5 years (or 12 months in the monthly variant) conditional on scenario paths for GDP/FDI; compare with ETS/ARIMA and ML.
7. Add EPB-based variant: country-group panel VECM or FMOLS/DOLS as robustness [only if the paper's data confirm].

## 5. Validation design
- Residual diagnostics: Portmanteau/LM autocorrelation, Jarque-Bera, ARCH, stability (roots of companion matrix, CUSUM).
- Out-of-sample: expanding window, 1- and 2-step ahead; with only ~16 points use leave-forward evaluation of the last 3-5 years; metrics MAPE/RMSE/MASE, DM test (small-sample HLN correction).
- Sensitivity to lag length and deterministic specification.

## 6. Libraries/tools
- Python: statsmodels (coint_johansen, VECM, adfuller, kpss), arch (unit-root tests), pandas. R: urca (ca.jo), vars, tsDyn, forecast.

## 7. Risks and data limitations
- Very small sample with EPB history; Johansen asymptotics unreliable; results fragile.
- Endogeneity/causality claims from VECM do not imply forecast gains.
- Aggregate analysis loses country/HS granularity; contributes little to core novelty beyond a benchmark.
- GDP frequency mismatch for monthly variant.

## 8. Effort estimate and deliverables
- 4 to 6 days: data/long series 1-2d; unit-root/cointegration 1d; VECM and forecast 1d; benchmark comparison 1d; write-up 1d.
- Deliverables: stationarity/cointegration test tables, VECM results, forecast comparison against ETS/ML, replication notes.

## 9. What to confirm in the full text
- Data source and exact series definitions (RMG earnings in US$ or Tk; GDP growth rate vs level).
- Lag order, deterministic trend case, and cointegration rank result.
- Reported long-run coefficients and speed of adjustment; causality test used and outcomes.
- Structural break handling and diagnostics.
- Scimago quartile (Q3 claimed).
