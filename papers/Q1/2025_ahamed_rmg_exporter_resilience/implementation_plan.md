# Implementation plan: Ahamed, Nummela, Vissak (2025) - Organisational resilience among Bangladeshi RMG exporters (qualitative)

**Access basis: ABSTRACT-ONLY.** The paper is a longitudinal qualitative study (jugaad/jugalbandi resilience) with no model or dataset we can reuse. This plan builds a QUANTITATIVE COMPLEMENT on EPB data (recovery paths, temporary vs lasting shifts); it is not a replication. Sample size, period, firms and findings details are unknown [FT].

## 1. Goal
Provide measurable evidence on resilience at destination/product level: how fast and how permanently export flows recovered after the COVID-19 shock and later VUCA episodes, and whether destination mix shifted lastingly (testing the "temporary resilience" claim).

## 2. Data required and EPB mapping
- Monthly US$ by country_iso2 x HS2 (RMG chapters 61/62/63 vs others), FY2010-11 to latest; fiscal-month calendar.
- Windows: pre-shock (FY2017-18 to Feb 2020), shock (Mar-Jun 2020), recovery (Jul 2020 onward), later disruption (Jul-Aug 2024).
- Optional external: buyer/market indicators (partner GDP, shipping cost) for interpretation only.

## 3. Preprocessing specific to this analysis
1. De-cumulate and check completeness of 2020 and 2024 months; flag negatives.
2. Seasonal matching: YoY and seasonally-adjusted (STL) series.
3. Destination-mix variables: country shares, HHI, share of top-3 markets, product shares within RMG (knit vs woven; categories by HS6 groups).
4. Fix HS vintage for the product dimension.

## 4. Method steps
1. Resilience indicators per series: resistance (maximum drop vs baseline), recovery time (months to regain baseline level), recovery slope, overshoot, persistence of post-recovery gap.
2. Temporary vs lasting shift test: structural-break/level-shift detection (ruptures, Chow, Bai-Perron) in destination shares; compare pre vs post mix with permutation tests; dissimilarity index (Bray-Curtis / Jensen-Shannon) of destination-share vectors by year.
3. Shock-and-recovery regression: counterfactual from ETS/SARIMA trained pre-2020; gap series = actual minus counterfactual; summarise by destination/product.
4. Clustering of recovery trajectories (k-means / DTW on indexed series) into resilient, delayed, lost groups; profile clusters by destination region and product.
5. Ties to forecasting: use resilience cluster and break flags as features/regime indicators in main models (ablation).
6. Baselines: simple YoY recovery comparison; non-RMG chapters as control group.

## 5. Validation design
- Robustness to baseline window choice, seasonal method, break-test settings; bootstrap CIs for recovery times.
- Out-of-sample sanity check: do resilience clusters predict later (2023-25) performance? Evaluate with rank correlation and classification accuracy on a time-ordered split.

## 6. Libraries
pandas, numpy, statsmodels (STL, ETS), ruptures, scipy, scikit-learn, tslearn (DTW clustering), matplotlib/seaborn.

## 7. Risks and limitations
- No overlap in method with a qualitative paper; link between firm practices and national export data cannot be tested (EPB lacks firm data).
- Recovery partly driven by price/inflation, demand rebound and order backlogs, not resilience practices.
- Aggregate US$ cannot separate volume from price.
- Causal language must be avoided; use "consistent with".

## 8. Effort and deliverables
- ~4-6 days: preprocessing (1), indicators (1.5), breaks and mix analysis (1.5), clustering and figures (1).
- Deliverables: resilience indicator table, destination-mix shift analysis, recovery-trajectory clusters, a discussion paragraph connecting to the qualitative literature.

## 9. Confirm in the full text
- Study period, number/type of exporters, and the framework's constructs (to align quantitative indicators).
- What "temporary" means in their findings (timing), so our windows match.
- Claims about market/product diversification that can be tested.
- Quartile status of Management International Review (Scimago).
