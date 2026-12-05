# Implementation plan

## Goal
Use Kabir (2025) as the policy framing and obtain destination/product baselines plus graduation scenarios on EPB data. NOTE: abstract/snippet-only; method details unknown.

## Data mapping to EPB
- Product category: EPB HS codes -> apparel (HS 61, 62; optionally 63) vs non-apparel.
- Destination: EPB country field -> EU27 (time-varying for UK exit), UK, USA, Canada, Japan, India, China, others.
- Time: fiscal year totals (and monthly where available), FY2010-FY2026.

## Preprocessing
1. Harmonise country names; assign EU membership by year (UK in EU before 2021).
2. Concord HS revisions; confirm USD valuation basis (FOB).
3. Build bloc x product panel.

## Method steps
1. Compute shares by bloc and product per FY; check that the EU+UK figure for FY2023-24 is near the paper's (about 56%).
2. Fit baseline models per panel cell (ETS, ARIMA, LightGBM).
3. Forecast FY2027-FY2030 with intervals.
4. Apply scenario multipliers (EU, UK, other) with parameters from literature (not from this paper unless confirmed).
5. Summarise loss vs baseline with uncertainty bands.

## Validation
Rolling-origin CV on annual/monthly data, MASE per bloc; sanity check of historical shares against the paper.

## Libraries
pandas, statsforecast, statsmodels, lightgbm, matplotlib.

## Risks
- Paper details unknown; scenario parameters must come from other sources.
- Annual data have few points (about 16), so use monthly data where possible.

## Effort
About 3-4 days.

## What to confirm in full text
Authors' affiliation, exact page range, DOI resolution, data source and period, estimation approach (descriptive vs econometric), numerical graduation impact by product/destination, policy recommendations.
