# Research plan: adapting Khiem et al. (2022, PLoS ONE) to the EPB dataset

1. Data collection: EPB country x HS monthly exports (2010-2026); competitor exports/unit values to the same destinations (Vietnam, India, Cambodia, Pakistan, China) from Comtrade/US OTexA/Eurostat; tariff and policy dates.
2. Preprocessing: compute unit values (value/quantity) where available; build price-gap features between Bangladesh and competitors; handle missing months; log transforms.
3. Select focus series: top destinations (US, Germany, UK, etc.) x main RMG HS chapters.
4. Base learners: linear, lasso, ridge, elastic net, k-NN, SVR, decision tree, random forest, gradient boosting, MLP.
5. Super learner: forward selection of base learners with an extra-trees meta-learner.
6. Horizons: 3, 6, 9 and 12 months ahead; use expanding-window (time-ordered) CV instead of a single split.
7. Evaluation: MAPE, RMSE, MASE; compare with SARIMA/ETS and LSTM.
8. Interpretation: SHAP to rank competitor and policy variables.
9. Report and discuss competitive-pressure findings.
