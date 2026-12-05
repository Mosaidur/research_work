# Implementation plan: Ginting, Razzaque & Hasan (2025), Export diversification in Bangladesh

**Evidence status: ABSTRACT-ONLY access** (RePEc record). The paper is policy-oriented; no model, dataset or empirical method is visible. Known: RMG concentration; anti-export bias from tariff protection; recommendations on tariff rationalisation, FDI, investment climate, logistics. Therefore this plan implements the DIVERSIFICATION MEASUREMENT and forecasting layer suggested in paper_info.md, not a replication. Items marked [FULL-TEXT] need confirmation.

## 1. Goal of adapting this paper
- Quantify export concentration and diversification at country x HS level from EPB data (HHI, Theil, new-product/new-market emergence) to give empirical backing to the paper's policy claims.
- Forecast non-RMG HS chapters by destination for tariff-reform/LDC-graduation stress tests.

## 2. Data required and mapping to EPB fields
- EPB: country_iso2, hs2/hs4/hs6, fiscal_year (and fiscal-month for seasonality), value_usd.
- External (for policy link): applied tariffs on Bangladesh imports (effective rate of protection / anti-export bias proxies, WITS/WTO), FDI inflows, logistics performance index (World Bank), export growth of comparator countries (Comtrade) [FULL-TEXT: which indicators the paper uses].
- Mapping: RMG = HS61+62 (+63 as option); non-RMG = remainder; sectors from HS section.

## 3. Preprocessing specific to this method
1. Annual FY panel at HS2/HS4/HS6 x country; consistent HS vintage via concordance.
2. Define "active" thresholds (>0, > US$ 10k) for extensive-margin counts.
3. Construct non-RMG series; separate exclusion of ready-made garments, leather, jute, frozen fish as sensitivity.
4. Account for FY2025-26 partial-year in concentration trends (use complete FYs or annualised with caution).

## 4. Method/model implementation steps
1. Concentration indices per FY: product HHI (HS4/HS6), destination HHI, normalised HHI, Theil decomposition (between/within HS chapter), RMG share, effective number of products/markets (1/HHI).
2. Margins decomposition: growth = intensive (existing pairs) + extensive (new products, new destinations), Hummels-Klenow style using Bangladesh pairs.
3. Emergence analysis: count of new HS6-country pairs per year with cumulative survival (Kaplan-Meier on export spells); product-space density if relatedness data available.
4. Forecasting: global model (ETS or LightGBM) per non-RMG HS chapter x destination group to FY2030-31; recompute projected HHI under baseline.
5. Policy scenarios: tariff-rationalisation scenario as a positive shock to non-RMG exports (e.g. +x% growth, elasticity assumptions) and graduation shock to RMG; show HHI trajectories under each [elasticities not in abstract; need FULL-TEXT or literature].
6. Validate descriptive stylised fact: RMG share and HHI compared with other sources (BB/BGMEA).

## 5. Validation design
- Indices: reconcile EPB totals with Bangladesh Bank/EPB annual totals; stability across HS levels.
- Forecast part: rolling-origin by FY, WAPE/MASE, DM test vs naive; evaluate HHI forecast error against realised HHI.
- Bootstrap CIs for HHI/Theil; spell-survival log-rank tests.

## 6. Libraries/tools
- Python: pandas, numpy, lifelines (survival), statsmodels, statsforecast, lightgbm, matplotlib/plotly. R: forecast, ineq/dineq, EconGeo for relatedness.

## 7. Risks and data limitations
- No quantitative method or data to replicate; policy claims (anti-export bias) cannot be tested using EPB data alone without tariff data.
- HS revisions create artificial new products; transshipment obscures destinations.
- Sparse non-RMG series at HS6; unstable forecasts.
- Scenario elasticities are assumptions.

## 8. Effort estimate and deliverables
- 6 to 8 days: indices/margins 2-3d; survival/emergence 1d; non-RMG forecasts 2d; scenarios 1d; write-up 1d.
- Deliverables: concentration/diversification time-series table, margins decomposition, new-pair survival curves, non-RMG forecast tables, policy-scenario HHI chart.

## 9. What to confirm in the full text
- Empirical content, if any: data, years, indicators and any regression/decomposition used.
- Quantitative evidence on tariff protection (nominal/effective rates, anti-export bias measure).
- Which non-RMG products/sectors they identify as high-potential.
- Concentration measures used and reported values for validation.
- Scimago quartile and whether it is open-access for citation of exact figures.
