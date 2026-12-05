# Research plan: using Paul et al. (2021, JBR) to inform the EPB study

1. Data collection: EPB monthly RMG exports by country (2010-2026); COVID-19 stringency and order-cancellation proxies; freight cost indices.
2. Preprocessing: mark COVID-19 periods (Mar 2020 onward) and recovery phases; seasonally adjust.
3. Descriptive recovery analysis: compute drop and recovery time by destination and HS chapter.
4. Link to the paper's challenge categories (demand, logistics, finance) to choose exogenous variables.
5. Modelling: include intervention dummies/change-point features in ARIMAX, XGBoost and LSTM models.
6. Evaluation: compare accuracy with and without shock features over the 2020-2022 window.
7. Discussion: relate empirical recovery patterns to the 23 expert-identified challenges.
