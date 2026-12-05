# Implementation plan: Razzaque, Rabi, Dey (2024), Fostering Export Diversification in Bangladesh (ADB South Asia WP)

**Basis: ABSTRACT/LANDING PAGE ONLY.** Known: review of export trends and concentration, obstacles to diversification, LDC graduation implications, policy proposals. Methodology, datasets and figures are not accessed; flagged [FULL-TEXT]. No numeric claim from the paper is used below.

## 1. Goal of using this item in our study
- Policy context and motivation for diversification forecasting under LDC graduation.
- Source of concentration facts to cross-check with EPB-derived indices (product and market concentration).
- Basis for scenario design (post-graduation preference erosion) in future-scope analysis.

## 2. Data required & mapping to EPB fields
- EPB country x HS annual values for FY2010-11 onward: product concentration (HHI by HS2/HS4/HS6), market concentration (HHI by country), RMG share (HS 61/62), number of active products and markets.
- Market-access data (external): tariff schedules, EU EBA/GSP status, US and other preferences, LDC graduation date; needed for scenarios.
- Paper's own data series are unknown; reconciling them with EPB happens after reading.

## 3. Preprocessing specific to the method
- Fiscal-year aggregation, HS harmonisation, threshold for active products, consistent classification level; keep a separate monthly index series for forecasting.
- Align country grouping (EU bloc, USA, other) with the paper's market grouping [FULL-TEXT].
- Preference-sensitive product flag: map HS lines to destinations with preferential access (needs tariff data).

## 4. Implementation steps
1. Read the paper fully [FULL-TEXT]; extract all concentration/diversification statistics, periods, definitions, and stated obstacles and policies.
2. Compute the same statistics from EPB under matching definitions; produce a reconciliation table (paper vs EPB, difference, reason).
3. Build concentration time series (annual and monthly) and trend plots.
4. Forecast concentration indices via bottom-up (forecast flows then compute) and direct approaches.
5. Define LDC-graduation scenarios (e.g. tariff increase on EU/UK/Canada-bound HS lines by assumed elasticity) as shocks to relevant series; clearly label as assumption-driven.
6. Report projected HHI and share paths under baseline vs scenario.
7. Write context section with citations to the paper's policy proposals.

## 5. Validation design
- Statistic reconciliation within tolerance (state tolerance); explain gaps by definitions/years.
- Back-test the index forecast on the last 2-3 FYs (few annual points; also monthly indices with rolling-origin).
- Scenario sensitivity: vary elasticity and timing; show ranges rather than point claims.
- Metrics for index forecasts: MAE, MASE vs naive.

## 6. Libraries/tools
pandas, numpy, statsmodels, matplotlib; optional WTO/ITC tariff data sources (verify access); spreadsheet for reconciliation.

## 7. Risks & data limitations
- Paper is descriptive/policy-oriented (inferred); no model to replicate.
- Without full text, we cannot confirm its data source or periods.
- Scenario elasticities are external assumptions and may not be defensible without sources.
- Short annual series; HS revision breaks.

## 8. Effort estimate & deliverables
- Reading and extraction: 1.5 days. Index computation and reconciliation: 2 days. Index forecasting: 2 days. Scenarios and external data: 3 days. Text: 1 day. Total about 9-10 days.
- Deliverables: reconciliation table, concentration series, forecast figures, scenario analysis note, context paragraph.

## 9. What to confirm in the full text
- Data source, years, HS level and definitions behind its concentration statistics.
- Which countries/blocs and products it identifies as at risk after graduation.
- Quantitative estimates of graduation effects, if any.
- Recommended policies and timeline.
- Exact citation (series number, pages).
