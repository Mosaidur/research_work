# Implementation plan: Dogan et al. (2023), Trade diversification and structural change review

**Basis: ABSTRACT/METADATA ONLY** (via search results). Known: bibliometric + thematic analysis of 386 documents (1966-2021), four clusters, link to SDG-9/SDG-13. Specific variable definitions and cited indices are unknown; steps needing them are flagged [FULL-TEXT].

## 1. Goal of using this item in our study
- Conceptual backbone for diversification/complexity features computed from EPB data (supply theory).
- Position our forecasting work against the four reported clusters (diversity and development; export/import diversification with openness and growth; environmental Kuznets curve; sustainability with diversification) and show none is predictive.
- Source of a keyword/search seed list for our own literature review on diversification.

## 2. Data required & mapping to EPB fields
- Country x HS value panel (USD, de-cumulated to fiscal-year totals) for diversification measures.
- Export concentration: HHI and Theil across HS4/HS6 (product) and across countries (market), per FY.
- Complexity-style features: revealed comparative advantage (needs world export totals by HS: external, e.g. UN Comtrade); Bangladesh-only proxies from EPB: product count, effective number of products/markets, RMG share.
- No EPB field covers environmental or SDG measures; those would be external.

## 3. Preprocessing specific to the method
- Aggregate to fiscal-year level (complete years only; partial FY2026-27 excluded or annualised separately).
- Harmonise HS versions to a common HS6 (concordance) so counts of active products are comparable across years.
- Apply a minimum-value threshold (e.g. active product if exports above a fixed USD cutoff) to avoid counting noise lines; test sensitivity.
- Keep monthly versions of indices for use as forecast features, lagged to avoid leakage.

## 4. Implementation steps
1. Read the paper [FULL-TEXT]; list the diversification and complexity measures, and variable definitions in each cluster.
2. Create a measures table (name, formula, data need, EPB-feasible yes/no).
3. Compute HHI, Theil, normalised entropy, active product/market counts by FY from the EPB panel.
4. If world totals are obtained, compute RCA, a product-space/complexity proxy for Bangladesh; otherwise document as limitation.
5. Plot trajectories; compare with published concentration claims.
6. Add lagged indices as covariates in ML forecast models; test feature importance.
7. Build a literature-positioning table (our contribution vs the four clusters).
8. Extract keywords from the paper for our own search string.

## 5. Validation design
- Sanity-check indices: sum of shares equals 1, sensitivity to HS level (HS2 vs HS4 vs HS6) and threshold.
- Forecast value of the features: compare model with vs without diversification covariates under rolling-origin CV (same split as the main benchmark); MASE and RMSE differences with DM test.
- Cross-check HHI against Razzaque et al. (2024) and IMF indices where reported.

## 6. Libraries/tools
pandas, numpy, scipy (entropy), statsmodels; optional `ecomplexity` / manual RCA code; matplotlib. Bibliometric replication (optional): bibliometrix (R) or VOSviewer.

## 7. Risks & data limitations
- Review is conceptual; gives no formulas for our use (inferred from abstract). Index choice will be ours.
- RCA/complexity need world trade data not in EPB.
- Environmental/SDG clusters are out of scope for the data we hold.
- HS revisions and zero-vs-missing affect product counts.

## 8. Effort estimate & deliverables
- Reading and measures table: 1 day. Index computation: 2 days. Covariate experiment: 1.5 days. Positioning table and text: 1 day. Total about 5-6 days.
- Deliverables: measures table, annual index dataset (parquet), trajectory figures, positioning paragraph.

## 9. What to confirm in the full text
- Names and definitions of the economic complexity and export quality measures reviewed.
- The four clusters' exact labels and representative papers.
- Search string, database (WoS/Scopus), inclusion criteria used for the 386 documents.
- Any developing-country or Bangladesh/South Asia coverage.
- Journal quartile.
