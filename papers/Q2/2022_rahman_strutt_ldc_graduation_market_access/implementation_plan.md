# Implementation plan: Rahman & Strutt (2022/2024), LDC graduation market-access costs (CGE)

**Evidence status: ABSTRACT-ONLY access.** paper_info.md records only an RePEc/search summary (CGE, GTAP-type database, ~4% household consumption fall under developed-country tariffs). The exact CGE variant, tariff scenarios, sector aggregation and closure are NOT known. Steps marked [FULL-TEXT] depend on reading the paper. We do not re-estimate a CGE model; we use its scenario logic as an external shock layer on top of data-driven forecasts.

## 1. Goal of adapting this paper
- Convert LDC-graduation tariff scenarios (post-2026 loss of preferences in EU/UK/Canada/other developed markets) into destination x HS scenario multipliers applied to baseline EPB forecasts.
- Produce baseline vs graduation scenario fans and an HS-level exposure ranking by tariff increase.

## 2. Data required and mapping to EPB fields
- EPB: country_iso2 -> destination; hs_code (HS2/HS4/HS6) -> product; fiscal_year + fiscal-month -> time; value_usd -> target.
- External (not in EPB): MFN vs LDC/GSP/EBA preferential tariff by destination x HS (WTO tariff download/ITC Market Access Map; WITS), partner list of developed markets, import-demand elasticities (Armington/trade elasticity values from literature or [FULL-TEXT] the paper's own).
- Mapping: destination groups EU27, UK, Canada, Australia, Japan etc. built from country_iso2; HS2 chapters mapped to GTAP-style sectors via a concordance (for RMG: HS61, HS62, HS63).

## 3. Preprocessing specific to this method
1. Build the de-cumulated monthly country x HS panel (see IMPLEMENTATION_PLAN.md); aggregate to annual FY and to destination-group x HS2.
2. Compute tariff-preference gap: delta_tariff(d,h) = MFN(d,h) - preferential(d,h) per destination and HS6, then export-weighted aggregation to HS2/HS4.
3. Compute exposure weights: share of FY2024-25 exports to affected destinations by HS (EPB-derived).
4. Fix HS vintage of tariff schedules (HS2022) and map EPB HS6 via concordance.

## 4. Method implementation steps
1. Baseline forecast per destination-group x HS2 (ETS/ARIMA and one ML model; reuse from other plan files) through FY2030-31.
2. Define scenarios: (S0) baseline with preferences; (S1) full MFN tariffs on affected destinations from graduation date (2026, with 3-year smooth transition for EU [FULL-TEXT: confirm transition assumptions]); (S2) GSP-plus/FTA partial retention; (S3) additional diversion shocks.
3. Scenario multiplier: Delta ln X(d,h) = -epsilon * Delta ln(1+tariff_pref_to_MFN); epsilon from literature range (e.g. 2-6 as sensitivity; replace by the paper's elasticities after [FULL-TEXT]).
4. Apply multiplier to baseline, with partial pass-through parameter pi in {0.5, 1.0}; produce point path plus bands over epsilon x pi grid.
5. Aggregate losses to total exports and RMG; compare with the paper's reported macro direction (household consumption ~-4%) only qualitatively, since outcome variables differ.
6. Rank HS chapters by (exposure share x tariff gap x epsilon).

## 5. Validation design
- Baseline model: rolling-origin by fiscal year (train to FY t, forecast t+1..t+3); metrics WAPE, MASE, sMAPE.
- Scenario layer cannot be validated out-of-sample; instead, back-test the elasticity logic on past tariff-preference events (e.g. EU EBA change, any available natural experiment) via PPML with tariff gap regressor [needs data]; report sign/magnitude consistency.
- Sensitivity/tornado analysis on epsilon, pi, transition length.

## 6. Libraries/tools
- Python: pandas, statsmodels, statsforecast, pyfixest (PPML) for elasticity check, numpy; matplotlib for fan charts. R: fixest, forecast. Optional: GTAP database NOT required.

## 7. Risks and data limitations
- Tariff data licence/availability; HS-level preferential rates for post-2026 are assumptions.
- EPB reports exports by destination of shipment, not final destination (transshipment), and no firm/rule-of-origin info.
- Scenario multipliers are partial-equilibrium; ignore general-equilibrium feedback, exchange-rate adjustment, FTAs signed later.
- Only 1-2 FYs may post-date graduation, so no validation possible.

## 8. Effort estimate and deliverables
- 7 to 9 days: tariff data collection/concordance 3d; baseline reuse 1d; scenario engine 2d; sensitivity+plots 1-2d; write-up 1d.
- Deliverables: scenario_multipliers.parquet, scenario forecast table by destination x HS2, exposure ranking table, fan-chart figures, short method note.

## 9. What to confirm in the full text
- Exact CGE model/version (GTAP version, base year, sector/region aggregation) and closure.
- Tariff scenarios: which countries/rates, transition periods, treatment of EU, UK, Canada, Japan, others.
- Trade elasticities and export-response parameters; reported sectoral/export effects (not only household consumption).
- Whether results are given by sector/destination so that multipliers can be calibrated directly.
- Quartile status (Scimago).
