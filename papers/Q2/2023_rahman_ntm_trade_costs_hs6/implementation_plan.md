# Implementation plan: Rahman & Strutt (2023), Trade-restricting impacts of NTMs in Bangladesh (inverse gravity, HS6 PPML)

**Evidence status: ABSTRACT-ONLY access** (full text restricted). Known: inverse gravity equation for bilateral trade costs; HS6 PPML gravity regression with a newly built NTM database; focus on IMPORTS; NTMs reduce imports. Unknown: trade-flow source, period, NTM coding, fixed-effect structure, regressors. Items marked [FULL-TEXT] need confirmation. We adapt the design to the EXPORT side.

## 1. Goal of adapting this paper
- Estimate an HS6 export-side PPML gravity model for Bangladesh and compute inverse-gravity implied trade costs as features for forecasting.
- Use the PPML structural model as a benchmark vs ML forecasts, with partner NTM/tariff variables.

## 2. Data required and mapping to EPB fields
- Dependent variable: exports X(c,h,t) in US$ from EPB at HS6 (country_iso2, hs6, fiscal year; annual because monthly HS6 is sparse).
- Gravity covariates: partner GDP, population, bilateral distance, contiguity (n/a), language/colonial ties, RTA/GSP/LDC-preference dummies (CEPII GeoDist/Gravity, WTO RTA database, WDI).
- NTM variables on destination side: TRAINS/UNCTAD NTM counts, WTO I-TIP/SPS/TBT notifications, applied tariff (WITS/MAcMap). Export-side NTM database must be built or downloaded.
- Inverse gravity needs domestic (internal) trade: Bangladesh production minus exports at sector level [data gap].

## 3. Preprocessing specific to this method
1. Annual HS6 panel by destination; keep zeros (PPML uses them); stabilise HS version (HS2012 base, concordance to HS2017/2022).
2. Merge covariates with year alignment (FY to calendar year mapping, July-June).
3. Construct NTM intensity (frequency/coverage ratio) by destination x HS (HS2/HS4 level if HS6 unavailable).
4. For inverse gravity: construct partner-country internal trade proxies (GDP-based) and sector production [FULL-TEXT: how authors do it].

## 4. Method/model implementation steps
1. Structural PPML: X(c,h,t) = exp(b1 ln GDP_c,t + b2 ln dist + b3 tariff + b4 NTM + b5 RTA/pref + FE_h,t + FE_c ...) with importer-product-year or importer-year plus product-year fixed effects; cluster SE by country-product (or country).
2. Spec comparison: with/without importer FE (to identify country-level covariates), with Bangladesh as single exporter so exporter FE absorbed; document identification limits.
3. Inverse gravity trade cost: tau(c,h,t) = (X_cc X_bb / X_cb X_bc)^(1/(2(sigma-1))) -1 with sigma in {4,6,8} as sensitivity; check against PPML-implied costs.
4. Forecasting use: (a) PPML fitted values as a feature; (b) NTM/tariff/trade-cost features in LightGBM; (c) one-step-ahead PPML forecasts using projected covariates.
5. Compare PPML vs GBM vs ETS on holdout; test whether trade-cost features improve ML.
6. Robustness: HS2/HS4 aggregation, excluding RMG, zero-inflated variants (ZIP) if overdispersion.

## 5. Validation design
- In-sample: RESET-style test for PPML, pseudo-R2, check over-dispersion with robust SE; sign/magnitude vs gravity priors.
- Out-of-sample: train through FY T, forecast FY T+1; rolling-origin; WAPE, RMSE on levels, MASE; DM test.
- Feature ablation: with/without NTM and trade-cost variables.

## 6. Libraries/tools
- Python: pyfixest (fepois), statsmodels GLM Poisson, lightgbm, pandas. R: fixest::fepois, ppmlhdfe equivalent in Stata (not required), gravity package.

## 7. Risks and data limitations
- Export-side NTM data are scarce; coverage of destination NTMs for 50+ partners is laborious.
- Single-exporter data limit identification of exporter-side terms; most variation from partner x product x time.
- HS6 sparsity and revisions; zeros ambiguous.
- Paper context is imports; behavioural mapping to exports is an extension not tested by the authors.

## 8. Effort estimate and deliverables
- 10 to 13 days: covariate/NTM data collection 4-5d; HS6 panel 2d; PPML 2d; trade-cost features and ML comparison 2-3d; write-up 1d.
- Deliverables: gravity panel parquet, PPML result tables, trade-cost feature file, benchmark comparison.

## 9. What to confirm in the full text
- Trade-flow data source, period, product coverage, and how zeros were treated.
- NTM database construction (source, coding, binary vs counts) and coverage.
- Exact PPML specification (fixed effects, clustering, variables) and trade-cost formula (sigma).
- Which partners are "leading partners" and whether any export analysis is reported.
- Scimago quartile.
