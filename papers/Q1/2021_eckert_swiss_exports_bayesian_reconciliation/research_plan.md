# Research plan adapted from: Forecasting Swiss exports using Bayesian forecast reconciliation

Target: Bangladesh EPB country-wise and HS-level export data, FY2010-2026.

1. Aggregate EPB data into a destination x HS hierarchy (HS2/HS4/HS6; country, region) and check additivity
2. Clean zeros and structural breaks (COVID FY2020, unrest FY2025)
3. Fit base forecasts per node: ETS, ARIMA, and one ML model
4. Apply bottom-up, top-down, OLS/WLS/MinT reconciliation; add non-negativity constraint
5. Rolling-origin evaluation with MASE, RMSSE and scaled pinball loss for intervals
6. Compare coherent vs incoherent accuracy by level, and by series sparsity
7. Sensitivity: reconciliation weights under shock years
8. Report policy-relevant aggregates (country totals, top HS) with intervals
