# Implementation plan

## Goal
Use this ADB working paper as the policy motivation and scenario source; add quantitative baselines on EPB data. Abstract/landing page only.

## Data mapping to EPB
EPB product (HS) x country exports, FY2010-FY2026, grouped into supported-sector flags (apparel HS 61/62 vs others) and destination blocs.

## Preprocessing
1. Concord HS revisions; harmonise countries.
2. Create sector and destination bloc keys.
3. Monthly and fiscal-year series.

## Method steps
1. Baseline forecasts per sector x bloc.
2. Scenario module: multiplicative shocks (parameters to be justified from literature, not from this paper unless confirmed).
3. Compute cumulative gap vs baseline FY2027-FY2030.
4. Sensitivity analysis on shock size.

## Validation
Rolling-origin CV for baselines; scenario sanity checks against historical shocks (COVID, 2022-23).

## Libraries
pandas, statsforecast, lightgbm, matplotlib.

## Risks
Scenario parameters are assumptions; causal policy claims not supported by forecasting.

## Effort
About 3-4 days.

## What to confirm in full text
Which support measures are reviewed and their magnitude; data used; any quantitative estimates; recommended timeline of phase-out; GSP+/EU timing assumptions.
