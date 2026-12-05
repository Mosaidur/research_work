# Research plan adapted from: Machine learning-assisted efficient demand forecasting using endogenous and exogenous indicators for the textile industry

Target: Bangladesh EPB country-wise and HS-level export data, FY2010-2026.

1. Collect monthly USD/BDT, partner exchange rates and interest rates (public central-bank data)
2. Build lagged exogenous feature sets
3. Fit LR, SVR, LSTM, GBM on RMG HS chapters by country
4. Fit baselines ARIMA/ETS
5. Rolling-origin evaluation
6. Ablation with and without exogenous variables
7. Check Diebold-Mariano significance
8. Interpret exchange-rate effects by destination
