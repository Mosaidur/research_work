# Implementation plan: Paul, Chowdhury, Moktadir, Lau (2021) - Supply chain recovery challenges after COVID-19 (RMG, Delphi + grey DEMATEL)

**Access basis: ABSTRACT-ONLY.** The paper contains NO forecasting model; it is an expert-survey MCDM study (23 challenges, 12 causal). The adaptation below is a data-driven COMPLEMENT (shock/recovery quantification), not a replication. Number of experts, challenge list, scales and grey-number conversion are not in paper_info and need full text [FT].

## 1. Goal
Use EPB data to quantify the COVID-19 shock and recovery of RMG-related exports by destination and HS chapter (61, 62, 63), giving empirical context and justified intervention dummies for our forecasting models. Optionally cross-check which expert-identified challenge categories (demand loss, order cancellation, buyer concentration, logistics) show up as measurable patterns.

## 2. Data required and EPB mapping
- Monthly US$ exports by country_iso2 x HS2 (61 knit, 62 woven, 63 made-ups; plus non-RMG chapters as control), fiscal-month series FY2010-11 to latest.
- Pre-shock baseline: FY2018-19 and Jul-2019 to Feb-2020; shock window Mar-Jun 2020 (fiscal-months 9-12 of FY2019-20); recovery window Jul 2020 onward.
- Optional external: shipping cost index, destination lockdown/GDP data (not in EPB; separate sourcing).

## 3. Preprocessing specific to this analysis
1. De-cumulate to monthly; confirm Mar-Jun 2020 values are present (cumulative reports for FY2019-20 must exist).
2. Seasonal adjustment or same-month-previous-year comparison (fiscal seasonality is strong).
3. Define destination groups (US, EU27, UK, others) and RMG vs non-RMG split using HS chapters.
4. Keep US$ level; compute year-on-year growth and index to baseline = 100.

## 4. Method steps
1. Compute shock depth: min of 3-month YoY growth in shock window vs baseline, per country and HS2.
2. Compute recovery time: months until 3-month moving average returns to >= 100% of the baseline (seasonally matched).
3. Detect structural breaks (ruptures PELT / Chow test on log levels) for the national, RMG, and top-10 destination series; report break dates vs 2020-03.
4. Fit intervention regression/ETS-with-dummy or SARIMAX with step/pulse/ramp dummies to estimate shock and persistence; use fitted dummy shapes as the "COVID covariates" in other models.
5. Rank destinations/HS by shock and recovery speed; descriptive linkage to the paper's challenge categories (buyer concentration via HHI of destination mix).
6. Optional: use rank correlations between shock depth and exposure indicators (partner HHI share, product knit/woven) - exploratory, no causal claim.
7. Baselines: simple YoY comparison and seasonal-naive counterfactual (what-if-no-COVID forecast from pre-2020 data via ETS) to measure the shock gap.

## 5. Validation design
- Counterfactual forecast trained on data up to Feb 2020, evaluated against actuals; robustness to alternative training windows.
- Metrics: percentage shortfall vs counterfactual, cumulative lost US$, recovery-month count, with bootstrap intervals; break-test p-values.

## 6. Libraries
pandas, numpy, statsmodels (SARIMAX, ETS), ruptures, scipy.stats, statsforecast, matplotlib/seaborn.

## 7. Risks and limitations
- No overlap in method: cannot reproduce DEMATEL results without expert survey data; the paper is context only.
- Causal attribution of challenges to EPB movements is not identifiable; claims must stay descriptive.
- Other concurrent shocks (price changes, BDT movements, Jul-Aug 2024 disruption) confound recovery metrics.
- EPB monthly values depend on successful de-cumulation; revisions can distort single months.

## 8. Effort and deliverables
- ~4-6 days: prep (1), shock/recovery metrics (1.5), breaks and intervention models (1.5), figures and write-up (1).
- Deliverables: shock-and-recovery table by destination and HS2, intervention-dummy definitions for downstream models, 3-4 figures, a literature-linking paragraph.

## 9. Confirm in the full text
- The 23 challenges and 12 causal ones, and their categories (to map to measurable covariates).
- Number and profile of experts, Delphi rounds, grey scale.
- Whether any quantitative export/order data are cited.
- Authors' recommendations for recovery that we could test against data.
