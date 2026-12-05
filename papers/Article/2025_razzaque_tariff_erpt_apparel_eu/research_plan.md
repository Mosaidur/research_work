# Research plan (adapting Razzaque et al. IGC 2025 to EPB)

1. Reproduce the descriptive step: EU apparel (HS 61, 62) values and unit values from EPB (value, quantity) FY2014-FY2023, compare with Comext-based figures.
2. Collect EUR/BDT nominal and real exchange rates and EU MFN/GSP tariffs (WITS).
3. Build a panel by HS product x EU destination country x year/month.
4. Fit baseline forecasts without exogenous variables (ETS, LightGBM).
5. Add exchange-rate and counterfactual-tariff regressors and compare accuracy.
6. Create post-graduation scenarios using the paper's pass-through elasticities (about 40% absorption, ERPT about 0.7) to adjust EU-bound price/value paths.
7. Separate woven (HS 62) and knit (HS 61) behaviours as in the paper.
8. Report forecast ranges by scenario and discuss limits (unit values are noisy).
