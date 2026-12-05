# Research plan (adapting Sprangers et al. 2024 to EPB)

1. Read the full text (arXiv 2310.12809) to extract the loss definition, aggregation matrix construction and training set-up (currently abstract-only).
2. Build the EPB hierarchy: total -> HS section -> chapter -> HS4 -> HS6, and a grouped dimension region -> country; construct the sparse summing matrix S.
3. Create monthly series with zero handling; define the temporal hierarchy (month, quarter, fiscal year).
4. Baselines: independent ETS/ARIMA, bottom-up, top-down, MinT reconciliation (statsforecast/hierarchicalforecast).
5. Implement a global bottom-level model (LightGBM or MLP) with standard loss, then with the sparse hierarchical loss.
6. Rolling-origin evaluation with level-wise RMSE/MASE and coherence checks.
7. Study scaling: runtime and memory vs MinT as number of country-HS series grows.
8. Analyse where hierarchy-aware training helps (sparse, small-country series).
9. Report findings and ablations (spatial vs temporal hierarchy).
