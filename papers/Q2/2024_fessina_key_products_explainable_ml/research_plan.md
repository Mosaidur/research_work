# Research plan (adapting Fessina et al. 2024 to EPB data)

1. Define the product universe: HS4 (and HS6 where feasible) exported by Bangladesh, FY2010-2026.
2. Since EPB is single-exporter data, obtain world export data (UN Comtrade/BACI) for a country panel to build the activation matrix; EPB used for Bangladesh-specific validation.
3. Compute RCA and binary activation (RCA>=1) per country-product-year.
4. Train per-product Random Forest/XGBoost to predict activation in t+k from the export basket at t.
5. Evaluate with ROC-AUC/PR-AUC on temporal holdout vs co-occurrence (product space) baseline.
6. Extract and statistically validate explainers (feature importance with permutation/null models; add SHAP).
7. Build the Bangladesh explainer network; identify enablers of candidate new exports.
8. Relate explainer complexity to target complexity (ECI/PCI).
9. Feed activation probabilities as features into export-value forecasts.
10. Discuss diversification policy.
