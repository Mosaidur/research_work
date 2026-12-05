# Implementation plan: Arizmendi (2026), Economic Relations between Bangladesh and Spain (MPRA 129179)

**Basis: ABSTRACT/SEARCH SUMMARY ONLY** (MPRA fetch failed); working paper, not peer reviewed. Known: augmented gravity model, 2000-2025, HAC standard errors, export elasticity to domestic GDP reported as 2.20, export volume decoupled from Spanish business cycle, keywords LDC graduation and ESG compliance. Variables, data sources and specification are unseen; flagged [FULL-TEXT]. The 2.20 figure comes from the IDEAS abstract and is unverified.

## 1. Goal of using this item in our study
- Gravity-specification benchmark and feature set for the Spain destination, then extension to all EPB destinations.
- Bangladesh-specific gravity evidence for citation, with explicit caution (non-peer-reviewed).
- Scenario ideas: LDC graduation and ESG/compliance effects on destination demand.

## 2. Data required & mapping to EPB fields
- Dependent variable: Bangladesh exports to destination j, annual (fiscal-year) USD from EPB; for Spain use country row "ES: SPAIN" (check exact label), aggregated from monthly de-cumulated data or the FY totals.
- Covariates (external; sources unknown in the paper): Bangladesh GDP, partner GDP, exchange rate, distance, trade-agreement/preference status, ESG-compliance proxy, LDC dummy.
- Note calendar vs fiscal year: the paper's years (2000-2025) may be calendar; EPB starts FY2010-11, so replicate only 2011-2025, a shorter window.

## 3. Preprocessing specific to the method
- Convert variables to logs (for log-linear OLS) or keep levels (for PPML); test stationarity (unit root/cointegration) since the paper uses time-series gravity with HAC errors [FULL-TEXT to confirm].
- Align fiscal-year exports with calendar-year GDP series (use fiscal-year GDP for Bangladesh; weighted average for partners).
- Create dummies for COVID and LDC graduation announcement/transition periods.

## 4. Implementation steps
1. Obtain and read the paper [FULL-TEXT]; extract equation, variables, estimator, diagnostics.
2. Build the Spain annual series from EPB; plot and compare with the paper's description.
3. Re-estimate an augmented gravity regression with HAC (Newey-West) errors on 2011-2025; compare the GDP elasticity with the reported 2.20 (differences expected given different data).
4. Extend to a panel of top-N destinations with importer fixed effects and clustered errors; then to HS2 level.
5. Use fitted gravity terms (partner GDP, exchange rate, etc.) as covariates for ML forecast models; compare with univariate models.
6. Run scenario: post-graduation preference removal for Spain/EU as a modified dummy or tariff term; label as illustrative.
7. Write comparison and citation text.

## 5. Validation design
- Residual diagnostics: autocorrelation, heteroskedasticity, stability (CUSUM) for time-series estimates; unit-root checks to avoid spurious regression.
- Out-of-sample: re-estimate on 2011-2022, predict 2023-2025; compare RMSE with naive and ML forecasts.
- Compare elasticity estimates across specification variants (log-OLS vs PPML).
- Report panel vs Spain-only consistency.

## 6. Libraries/tools
statsmodels (OLS with HAC, ADF/KPSS, cointegration tests), pyfixest, pandas, scikit-learn/lightgbm for ML extension, World Bank/IMF data downloads (verify terms).

## 7. Risks & data limitations
- Single partner and aggregate exports; very few annual observations (about 15 within EPB coverage) so estimates are fragile.
- Non-peer-reviewed; reported numbers unverified; spurious regression risk if variables are non-stationary.
- Fiscal vs calendar year mismatch; missing ESG-compliance measure.
- Extending to HS level needs matching external covariates, which are not available at that detail.

## 8. Effort estimate & deliverables
- Reading: 1 day. Spain series and covariates: 2 days. Time-series gravity replication: 2 days. Panel extension: 2.5 days. ML covariate test and scenario: 3 days. Text: 1 day. Total about 11-12 days.
- Deliverables: Spain series dataset, gravity estimates and diagnostics, panel gravity results, scenario note, citation paragraph.

## 9. What to confirm in the full text
- Model equation, variables, data sources, units and years (fiscal vs calendar).
- How the 2.20 elasticity is defined and tested; diagnostics for non-stationarity.
- Definition and measurement of ESG-compliance and LDC variables.
- Any out-of-sample or forecasting evaluation; limitations stated.
- MPRA version/date and peer-review status.
