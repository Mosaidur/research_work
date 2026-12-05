# Implementation plan: Joki & Haque (2022), Bangladesh international trade, gravity model with PPML fixed effects

**Evidence status: ABSTRACT-ONLY access** (RePEc). Known: 52 partners, 1995-2018, 3,168 observations, PPML fixed effects (Silva-Tenreyro); exports rise with own income and partner development; distance matters little, partner tariffs not significant (GSP). Unknown: variable list, FE structure, data sources, whether total trade or exports is the dependent variable. Items marked [FULL-TEXT] need confirmation.

## 1. Goal of adapting this paper
- Build a baseline PPML gravity specification for the EPB export panel (country x year, then country x HS), update the sample to FY2025-26, and use fitted values as ML features.
- Test whether the paper's findings (weak distance/tariff effects, GSP) still hold after 2018 and for HS-level exports.

## 2. Data required and mapping to EPB fields
- Dependent variable: exports X(c,t) US$ from EPB (country_iso2, fiscal_year; aggregate across HS; then HS2 sectors).
- Covariates: partner GDP and GDP per capita (WDI), Bangladesh GDP, population, distance (CEPII), common language/colony, applied tariff (WITS), RTA/GSP/EBA dummy, bilateral exchange rate or REER.
- EPB covers FY2010-11 onward only; the paper's 1995-2009 years are not available in the EPB set.
- Time alignment: FY (July-June) to calendar-year covariates, using average of the two calendar years or lag-weighted mapping.

## 3. Preprocessing specific to this method
1. Build FY country-level export panel; include zeros for partners with no exports (balanced partner list ~50-100 countries).
2. Merge static and time-varying gravity variables; take logs of GDP, distance; keep tariffs in ln(1+t).
3. Handle country code harmonisation (ISO2 -> ISO3, partner changes, EU treatment).
4. Create period dummies for COVID FY2019-20, FY2021 and 2024 unrest.

## 4. Method/model implementation steps
1. Pooled PPML: X_ct = exp(b0 + b1 ln Y_c,t + b2 ln Y_BD,t + b3 ln dist_c + b4 ln pcGDP_c + b5 tariff_ct + b6 RTA/GSP_ct + b7 ln REER) with year effects; cluster SE by country.
2. FE specification: country (partner) FE plus year FE (time-invariant distance absorbed) per paper's PPML-FE; Hausman-type comparison with PPML RE not needed; report both.
3. Extension to HS level: X_cht with partner-year and product-year fixed effects (HS2 first; HS4 as robustness).
4. Subperiod stability: FY2011-FY2018 (comparable to paper) vs FY2019-FY2026.
5. Forecast design: PPML conditional forecast with projected covariates (IMF WEO GDP projections); fitted gravity value and residual as features for LightGBM; compare to ETS.
6. Diagnostics: RESET test, check for separation (ppmlhdfe-style), compare PPML with log-OLS to demonstrate zero/heteroskedasticity bias.

## 5. Validation design
- In-sample fit: pseudo-R2, correlation fitted vs actual, residual plots by region.
- Out-of-sample: train through FY T, predict FY T+1 using realised covariates (conditional) and projected covariates (unconditional); rolling origin; RMSE, WAPE, MASE; DM test vs ETS/naive.
- Replication check: restrict to FY2011-18 and compare signs with paper's reported findings.

## 6. Libraries/tools
- Python: pyfixest (fepois), statsmodels GLM Poisson, linearmodels, lightgbm, wbgapi, pandas. R: fixest, gravity, sandwich.

## 7. Risks and data limitations
- EPB panel is a single exporter: no exporter FE identifies and importer-side variables dominate; partner-specific FE absorb distance.
- Short panel (15-16 FYs) vs 24 years in paper; fewer degrees of freedom with FE.
- Trade-partner confounders such as GSP/EBA are time-varying and must be coded manually.
- Mismatch between FY and calendar-year covariates.

## 8. Effort estimate and deliverables
- 6 to 8 days: covariate merge 2-3d; PPML specs and diagnostics 2d; forecast/ML feature link 1-2d; write-up 1d.
- Deliverables: gravity panel parquet, regression tables, fitted-value feature file, forecast comparison table.

## 9. What to confirm in the full text
- Dependent variable (exports vs total trade), variable definitions and data sources.
- FE structure (country, time, pair) and whether they include GSP/RTA dummies.
- Reported coefficients/signs for replication check; tariff definition.
- Sample list of 52 partners and treatment of zeros.
- Scimago quartile (Q3 claimed).
