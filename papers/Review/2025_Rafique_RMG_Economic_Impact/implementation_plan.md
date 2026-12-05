# Implementation plan: Rafique and Islam (2025), Economic impact, challenges and recommendations of RMG in Bangladesh

**Basis: ABSTRACT/LANDING PAGE ONLY.** Known: PRISMA systematic review plus comparative analysis; reported RMG share of export revenue (8.29% as given in paper_info, which looks odd against the usual RMG dominance and must be verified), >5 million workers, challenges and recommendations with focus on diversification. Paper count and specifics unseen; flagged [FULL-TEXT].

## 1. Goal of using this item in our study
- Cite for RMG dependence and the diversification gap in the introduction and background.
- Use its challenge list to choose exogenous drivers and scenarios (e.g. LDC graduation, compliance, wages, technology).
- Provide a qualitative complement to our quantitative country/HS forecasts; test whether non-RMG HS chapters are growing.

## 2. Data required & mapping to EPB fields
- EPB country x HS annual and monthly values: RMG = HS chapters 61 (knit), 62 (woven), and optionally 63 (made-up textiles) [definition to be fixed and justified].
- Compute RMG share of total exports by FY and by destination; non-RMG growth rates by HS chapter.
- Scenario drivers (external, not EPB): wage index, exchange rate, EU/US market access changes, LDC graduation date.

## 3. Preprocessing specific to the method
- Aggregate HS chapter groups into RMG vs non-RMG; keep knit (61) vs woven (62) split (future scope in paper_info).
- Fiscal-year share calculation on complete years; monthly shares for modelling with de-cumulated data.
- Destination concentration: HHI by country within RMG and for non-RMG separately.
- Reconcile the 8.29% figure by computing share from EPB totals; note the metric basis (possibly GDP share vs export share).

## 4. Implementation steps
1. Read the paper [FULL-TEXT]; extract the RMG share figure with its denominator, challenges list, recommendations, and PRISMA counts.
2. Compute RMG share and non-RMG trends from EPB; produce a validation table versus the paper's statements.
3. Map each challenge to a testable driver or scenario (table: challenge, proxy, data source, model use).
4. Forecast RMG and non-RMG series separately (best models from main benchmark), then total.
5. Define scenarios (e.g. reduced demand from key markets; post-graduation tariff change) as shocks to RMG destination series; document assumptions.
6. Estimate how forecast uncertainty varies with RMG concentration (error vs share by country).
7. Optional: knit vs woven forecasts.
8. Write background paragraph and scenario section.

## 5. Validation design
- Share-reconciliation check against published figures (EPB/BGMEA) rather than relying on the paper.
- Forecast evaluation with rolling-origin (last 2-3 FYs; horizons 1, 3, 6, 12), MASE/WAPE for RMG, non-RMG and total.
- Scenario sanity: compare scenario paths to historical shock episodes (COVID FY2019-20).
- Test whether non-RMG growth is statistically distinguishable from zero (trend test with HAC errors).

## 6. Libraries/tools
pandas, statsmodels, statsforecast, matplotlib; spreadsheet for challenge-to-driver map; Zotero.

## 7. Risks & data limitations
- Qualitative review; scenario parameters are our assumptions, not derived from the paper.
- Abstract-only: the 8.29% figure and counts unverified.
- HS chapter definition of RMG affects shares; EPB may classify some items differently.
- External driver data limited or annual only.

## 8. Effort estimate & deliverables
- Reading: 1 day. Share/trend computation: 1.5 days. Driver map: 1 day. Segment forecasting: 2 days. Scenarios: 2 days. Text: 1 day. Total about 8-9 days.
- Deliverables: share/trend tables, challenge-to-driver table, RMG vs non-RMG forecasts, scenario figure, background paragraph.

## 9. What to confirm in the full text
- Meaning and source of the 8.29% figure.
- Number of studies included and PRISMA criteria.
- Full list of challenges and recommendations; any quantitative comparison data.
- What the comparative analysis compares (countries, years).
- Journal indexing/quartile.
