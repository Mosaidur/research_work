# Implementation plan: Dey, Islam & Saha (2025), trade structure and potential of Bangladesh (augmented gravity, PCSE)

**Evidence status: ABSTRACT-ONLY access** (abstract/search snippets; PDF unreadable). Known: augmented gravity model, 29 partners, 1999-2019; economic remoteness and per-capita GDP disparity (Linder hypothesis); PCSE estimator; national income, partner size, relative currency price significant; remoteness and GDP disparity negative; trade slightly exceeds predictions (small untapped potential). Unknown: dependent variable (exports/imports/total trade), data sources, exact specification, how potential is computed. Items marked [FULL-TEXT] need confirmation.

## 1. Goal of adapting this paper
- Add remoteness, relative-income (Linder) and exchange-rate variables to the EPB gravity panel and compute export potential (actual vs predicted) at country and HS level, post-2019 data included.
- Compare gravity-based potential scores with ML-based forecasts and use as features.

## 2. Data required and mapping to EPB fields
- EPB: exports by country_iso2 and fiscal_year (HS2/HS4 for extension), value_usd. EPB starts FY2010-11 so the paper's 1999-2010 years need not be replicated.
- Covariates: GDP, GDP per capita, population (WDI), distance (CEPII), exchange rate/relative price (bilateral real exchange rate from IMF/WDI), border/language dummies.
- Remoteness: Remote_i = sum_j dist_ij / (GDP_j / GDP_world) (Head-Mayer style) computed from distance matrix and world GDP; Linder variable: |ln pcGDP_BD - ln pcGDP_partner|.

## 3. Preprocessing specific to this method
1. FY country-level panel of 30-100 partners (extend beyond 29), zeros kept; balance the panel if PCSE requires balanced data (PCSE needs balanced panel or pairwise handling).
2. Build remoteness and Linder indices annually; real exchange rate deflated by CPI; log transforms.
3. Time alignment FY vs calendar; deflation of trade values if the paper uses real values [FULL-TEXT].
4. Stationarity/panel unit-root tests (IPS, Levin-Lin-Chu) for panel gravity variables with T~16.

## 4. Method/model implementation steps
1. Estimate pooled OLS in logs with Panel-Corrected Standard Errors (Beck-Katz, AR(1) correction, heteroskedastic panels and contemporaneous correlation).
2. Estimate PPML with partner FE (robust alternative handling zeros) and compare coefficient signs and sizes with PCSE.
3. Potential index: P_ct = X_hat_ct / X_ct (or (X_hat - X)/X_hat); classify partners as untapped (>1) or over-traded; compute for HS2 chapters in the extension (partner x HS potential matrix).
4. Compare potential ranking with ML: out-of-sample predicted vs actual; use gravity prediction and residual as ML features.
5. Post-2019 stability test (Chow/structural dummy) incl. COVID and Russia-Ukraine years.

## 5. Validation design
- In-sample: R2, F-tests, Wooldridge serial correlation test, Pesaran CD test for cross-sectional dependence, Modified Wald heteroskedasticity test.
- Out-of-sample: train through FY T, predict T+1 (rolling), metrics RMSE/WAPE/MASE; DM vs ETS and GBM.
- Replication check: restrict to 29 partners/2011-2019 for comparable signs.

## 6. Libraries/tools
- Python: linearmodels (PanelOLS), statsmodels, pyfixest (fepois), lightgbm, wbgapi. R: plm, pcse, fixest, gravity. Stata equivalent (xtpcse) not required.

## 7. Risks and data limitations
- PCSE needs T >= N-ish behaviour; EPB T=15 with N up to 100 gives unreliable contemporaneous covariance estimates (prefer N small or PPML with clustered SE).
- Single exporter; bilateral variables confound with partner FE.
- Potential measure is sensitive to specification and not a forecast.
- Mixed small-journal reliability; results should be treated as indicative.

## 8. Effort estimate and deliverables
- 5 to 7 days: covariates/indices 2d; PCSE+PPML models 2d; potential maps and ML link 1-2d; write-up 1d.
- Deliverables: gravity panel, regression tables, potential index table by country (and HS2), ML feature file.

## 9. What to confirm in the full text
- Dependent variable and whether exports are analysed separately from imports.
- Exact PCSE options (AR1, heteroskedastic panels) and remoteness/relative price definitions.
- Partner list and data sources; treatment of zeros and real vs nominal values.
- How potential is defined and reported numerical results.
- Indexing status (Q4/unindexed unverified).
