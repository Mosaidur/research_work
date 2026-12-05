# Implementation plan: Raihan, Khorana & Uddin (2022), LDC graduation, RCEP and CPTPP (GTAP CGE)

**Evidence status: ABSTRACT-ONLY access** (university repository page). Known: GTAP CGE scenario simulation; graduation alone cuts GDP ~1.53% and RMG exports ~11.8%; larger losses with RCEP/CPTPP (incl. US/UK joining CPTPP). Not known: GTAP version, tariff shock sizes by market, sector aggregation, closure. Steps marked [FULL-TEXT] need confirmation. No CGE re-estimation is planned.

## 1. Goal of adapting this paper
- Use its shock sizes as benchmark/scenario inputs for forecasts built from observed EPB country-wise exports, giving an empirical counterpart to the CGE RMG loss of 11.8%.
- Compare forecast-based graduation impact for EU, UK, US, Canada and mega-FTA members against the CGE benchmark.

## 2. Data required and mapping to EPB fields
- EPB: country_iso2, hs_code (HS61/62/63 and total), fiscal_year/fiscal-month, value_usd.
- External: scenario flags/tariff changes by destination (EU/UK/Canada from 2026; RCEP/CPTPP member lists with entry dates), partner GDP or import demand (optional), tariff schedules (WITS/ITC MAcMap) [FULL-TEXT for the paper's own shock sizes].
- Mapping: country_iso2 -> bloc membership table (EU27, UK, CA, RCEP, CPTPP, US) with time-varying indicator.

## 3. Preprocessing specific to this method
1. De-cumulate to monthly; aggregate to RMG (HS61+62+63) by destination bloc and fiscal year.
2. Build bloc-level time series: EU, UK, US, Canada, RCEP-members, CPTPP-members (note overlap: use non-exclusive flags, or exclusive hierarchy documented).
3. Construct scenario dummies/tariff-change variables: grad_t (0 before 2026 and phase-in profile after), fta_t, with a transition path [FULL-TEXT: EU 3-year grace].
4. Log transform; handle COVID and 2024 disruption dummies.

## 4. Method/model implementation steps
1. Baseline: ETS/ARIMA (and optionally a global GBM) per bloc RMG series, forecasting FY2026-27 to FY2030-31 without graduation effect.
2. Scenario A: graduation only. Apply multiplicative shock calibrated so aggregate RMG falls by the paper's 11.8% in the long run (as calibration case), then redistribute by destination via tariff-gap-weighted exposure (EU/UK/Canada larger than US where no LDC preference exists).
3. Scenario B/C: add RCEP/CPTPP competitor shocks by lowering Bangladesh's relative position in member markets (calibrated to [FULL-TEXT] reported losses).
4. Alternative data-driven shock: estimate PPML of export value on log(1+tariff gap) and bloc x year effects using historical variation; compare implied effect to 11.8%.
5. Output: scenario paths with bands (low/central/high shock) and the implied percent deviation from baseline per destination.

## 5. Validation design
- Baseline: rolling-origin FY holdouts (forecast 1-3 FY ahead), metrics MASE, WAPE, RMSE; DM test vs seasonal naive.
- Scenario consistency: check that calibrated aggregate shock reproduces paper benchmark; report gap between data-driven PPML elasticity and CGE-implied one.
- Counterfactual placebo: apply shock logic to a past date (e.g. FY2020) to verify no spurious drift.

## 6. Libraries/tools
- Python: pandas, statsmodels (ETS/ARIMA), pyfixest or statsmodels GLM Poisson (PPML), lightgbm (optional), matplotlib. R: forecast, fixest.

## 7. Risks and data limitations
- CGE magnitudes depend on GTAP base year, closure and elasticities, which are unknown; copying 11.8% may be inappropriate for the current structure.
- EPB destination is shipment destination; EU aggregate via member countries needs complete ISO map.
- Few post-graduation observations; scenario is not testable.
- RCEP/CPTPP effects on Bangladesh exports are indirect (trade diversion) and hard to separate in observed data.

## 8. Effort estimate and deliverables
- 6 to 8 days: bloc mapping/tariff data 2d; baselines 1d; scenario calibration 2d; PPML check 1d; plots/write-up 1-2d.
- Deliverables: bloc-level RMG panel, scenario forecast tables, comparison chart vs 11.8% benchmark, reproducible notebook.

## 9. What to confirm in the full text
- GTAP version/base year/closure and sector aggregation (is RMG split into knit/woven?).
- Tariff shocks applied by destination and transition assumptions.
- Whether results are given by destination/sector so calibration can be destination-specific.
- Definition of the 11.8% (long-run, % deviation from which baseline, by year?).
- Which mega-FTA scenarios and what assumptions on US/UK accession.
- Scimago quartile (Q2 unverified).
