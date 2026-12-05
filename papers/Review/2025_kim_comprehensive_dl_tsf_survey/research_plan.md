# Research plan: adapting "A Comprehensive Survey of Deep Learning for Time Series Forecasting: Architectural Diversity and Open Challenges" (2025) to the EPB dataset

1. Data audit: load EPB country-wise and HS-level export records FY2010-2026; standardize country names, HS codes (2/4/6 digit), currency (USD) and period (fiscal year; monthly if available); flag missing values and the incomplete FY2026.
2. Series construction: build panels at country, HS chapter and country x HS levels; classify series as dense, sparse or intermittent; apply log or Box-Cox transforms where appropriate.
3. Baselines: naive, seasonal naive, ETS, ARIMA per series, plus a gradient-boosting global model with lag features.
4. Core method: implement the approach from this paper (architecture checklist and distribution-shift framing) using its public code or an equivalent library, adapting window length and horizon to the short history.
5. Validation: rolling-origin cross-validation with FY holdouts; metrics MASE, sMAPE/WAPE and RMSSE; Diebold-Mariano tests versus baselines.
6. Shock handling: add dummies or regime flags for COVID-19, policy changes and graduation milestones; run ablations with and without them.
7. Coherence: reconcile country, HS and total forecasts (e.g., bottom-up, MinT) and measure the accuracy change.
8. Analysis: report errors by country group (EU, USA, others) and by product group (RMG vs non-RMG); give interpretation for policy.
9. Robustness: sensitivity to history length, transformations and hyperparameters; document reproducibility.
10. Write-up: position the results against the literature, state limitations (short history; this source was read at abstract level only) and outline future work.
