# Research plan (adapting Pan et al. 2024 to EPB data)

1. Assemble Bangladesh export panel (destination x year, optionally x HS) 2010-2026 from EPB.
2. Add gravity covariates: partner GDP, population, distance, tariffs, trade agreements and preference schemes (EBA/GSP/SAFTA/APTA), exchange rate.
3. Baseline: PPML gravity model with partner and year fixed effects.
4. Stage 1: train a tree model and use SHAP to select influential variables.
5. Stage 2: fit factorization machines (or interaction-aware models) on selected variables.
6. Compare with gravity baseline and time-series models using out-of-sample RMSE/MAE (hold out latest years).
7. Interpret SHAP and interaction effects; run LDC-graduation scenarios.
8. Report limitations (venue/replication details of source paper unverified).
