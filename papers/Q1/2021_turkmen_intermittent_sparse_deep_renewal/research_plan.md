# Research plan adapted from: Forecasting intermittent and sparse time series: A unified probabilistic framework via deep renewal processes

Target: Bangladesh EPB country-wise and HS-level export data, FY2010-2026.

1. Compute ADI and CV2 for each country x HS series and quantify the sparse share
2. Define zero-handling rules and minimum-history filter
3. Baselines: naive, Croston, SBA, TSB, ETS
4. Fit a renewal-style model (NB likelihood, optionally RNN) via GluonTS-like tooling
5. Rolling-origin evaluation with MASE/RMSSE and P50/P90 quantile loss
6. Compare by sparsity class
7. Feed sparse-series forecasts into the hierarchical reconciliation step
8. Discuss policy use for emerging products/markets
