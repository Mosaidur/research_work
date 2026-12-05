# Implementation plan

## Goal
Use the paper's data design and pass-through elasticities to add exogenous drivers and scenarios to EPB-based HS-level, EU-destination export forecasts.

## Data mapping to EPB
- Paper: Comext HS-8 apparel exports to EU, 2014-2023; unit value = value/quantity.
- Ours: EPB HS apparel (chapters 61, 62) x EU country, value (USD) and quantity; unit value computed as USD/kg or per unit where quantity is available.
- External: IMF IFS exchange rates, WITS tariffs (EU MFN, GSP).

## Preprocessing
1. Filter EPB to EU destinations (27 members; UK separate).
2. Convert USD to EUR using monthly EUR/USD for comparability.
3. Clean quantity units; drop products with inconsistent units.
4. Merge tariff and exchange-rate series.

## Method steps
1. Replicate descriptive unit-value comparison.
2. Dynamic panel regression with product, destination and year fixed effects (linearmodels/statsmodels).
3. Forecast models with and without exogenous regressors (LightGBM, ETS, N-BEATSx or TFT).
4. Apply scenario multipliers from reported elasticities.
5. Compare forecast error and scenario range.

## Validation
Rolling-origin evaluation of the exogenous vs non-exogenous models; check sign/magnitude of pass-through coefficients against the paper.

## Libraries
pandas, statsmodels, linearmodels, lightgbm, neuralforecast.

## Risks
- EPB quantity units are heterogeneous; unit values are noisy.
- Synthetic control counterfactual tariff series is not available; needs reconstruction or substitution.
- Policy timing (EU extension to 2029) changes the scenario window.

## Effort
About 1-1.5 weeks.

## What to confirm in full text
Exact regression equations and coefficient tables; sample size; synthetic-control donor pool and weights; robustness results (only skimmed); stated limitations and future work; any DOI or series citation.
