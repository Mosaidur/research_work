# Research Plan

## Title
Explainable AI-Based Assessment of Export Market Concentration and Destination Diversification in Bangladesh

## IEEE track
Track 5: Trustworthy AI, Secure Intelligence, and Responsible Computing.

Note: references below as [n] point to the numbered list in Literature_Review.docx in this folder. Most of those papers were read at abstract level only; claims attributed to them are "as claimed; verify".

## 1. Motivation
- Bangladesh's exports are reported to be concentrated in one sector (garments) [35, 36] and in a few destinations. One abstract reports the EU and UK took about US$21.9 billion (about 56 percent) of merchandise exports in FY2023-24 [37]; this figure has not been verified and should be reproduced from the data.
- LDC graduation (November 2026 per [Razzaque et al. 2025 ADB, in the project collection]) may remove preferential access in some markets; scenario studies project losses [38, 39]. Destination dependency is therefore a policy-relevant risk.
- Policy decisions about market diversification affect firms and workers, so analytical tools should be transparent and auditable, which is the Trustworthy AI and responsible computing angle.

## 2. Problem statement
Bangladesh's destination-level export structure is described qualitatively in the policy literature, but there is no reproducible, explainable analysis in the reviewed collection that (a) quantifies destination dependency over time from country x product records, (b) shows which products depend on which markets, (c) screens alternative markets for potential, and (d) explains destination-level export performance in a way a policy audience can inspect. The paper addresses this using the EPB country-wise export files (FY2010-11 to FY2026-27, partial for the latest years).

## 3. Objectives
1. Measure destination concentration and its trend using HHI, normalised HHI, effective number of markets, top-1 and top-5 shares, entropy and Theil.
2. Identify product-level concentration across destinations and the products most exposed to single markets.
3. Group destinations by trade profile (K-Means, Hierarchical Clustering) and screen alternative markets using growth, size and accessibility.
4. Explain destination-level export performance with Random Forest and SHAP (with feature importance as cross-check), benchmarked against a PPML gravity model.
5. Provide a transparent, reproducible and limitation-aware analytical framework (Trustworthy AI checklist).

## 4. Research questions
- RQ1: How dependent is Bangladesh on its major export destinations?
- RQ2: Which products are concentrated in particular markets?
- RQ3: Which alternative markets show potential?
- RQ4: What factors influence destination-level export performance?

## 5. Research gap (evidence-linked)
Numbers refer to the gap list in the literature review (Section 5) and the reference list.
1. Explainable trade-ML papers concern product activation [20], bilateral flows with PTA provisions [21], aggregate Saudi exports [22] or one shrimp market [24]; none in the collection uses Bangladesh destination x HS data. (Scholar not searched; re-check before claiming.)
2. Bangladesh concentration is stated in policy papers [35, 36] and one abstract [37]; a reproducible index pipeline from EPB releases is not found in the collection.
3. Bangladesh gravity studies are aggregate and end in 2018-2020 [14, 15, 16].
4. Diversification ML is product-focused [7, 19, 20], with the destination margin under-modelled.
5. Explanation stability and correlated-feature handling are not reported in the abstracts of trade-ML papers using SHAP [21, 22, 24], although XAI literature flags them [28, 34].
6. LDC graduation effects are mostly scenario-based CGE [38, 39].

## 6. Novelty
- Destination-level, explainable assessment on a national country x HS record set not used in the reviewed papers (to be confirmed by a repeat search).
- Combination of transparent indices, clustering and SHAP in one auditable workflow, with a gravity benchmark in line with [13] and the interpretable-baseline argument of [31].
- Explicit stability and correlated-feature analysis of SHAP, and a data-provenance statement for cumulative-release data.

## 7. Our contributions
- A cleaned and documented destination x product x year dataset from EPB releases, with parsing and validation rules.
- A set of concentration and diversification measures (HHI, normalised HHI, effective number, entropy, Theil, per-product destination HHI, entry and exit counts) with formulas and a time series for Bangladesh.
- Destination clusters and an alternative-market score (growth x size x accessibility), presented as screening, not a forecast.
- A Random Forest with SHAP analysis of destination-level performance, compared with PPML gravity, with stability checks.
- A Trustworthy AI checklist for this type of analysis, and open code.

## 8. Hypotheses and expected results (expectations only)
These are expectations to test; no results exist yet.
- H1: Destination concentration is high and dominated by a few developed-market partners; the trend over FY2010-11 onward is to be determined from the data (direction not assumed).
- H2: Product concentration across destinations differs between garment chapters and non-garment chapters; non-garment products may show higher single-market dependence, to be tested.
- H3: Clusters of destinations separate large mature markets from small fast-growing ones; the number of clusters will be chosen by validity indices, not fixed in advance.
- H4: Tree ensembles will fit destination export performance at least as well as a PPML gravity benchmark on out-of-sample years, as suggested by [13, 18, 19]; this may fail, and a negative result will be reported.
- H5: Lagged exports and partner size will rank high in SHAP; whether external drivers such as tariff or agreement status add value depends on data availability.
- Expected outcome: ranked alternative-market candidates with their growth, size and accessibility components shown, and a transparent list of limitations.

## 9. Proposed IEEE-style paper organisation
1. Abstract and keywords.
2. Introduction: dependency problem, gap, contributions, research questions.
3. Related work: concentration measures and theory [1-9]; gravity and bilateral prediction [10-16]; ML for trade [17-26]; XAI and trustworthy AI [27-34]; Bangladesh context [35-40].
4. Data and preprocessing: EPB files, parsing, de-cumulation, harmonisation, external covariates (labelled external).
5. Methods: indices, RCA where world totals are available, clustering, Random Forest, PPML benchmark, SHAP, market scoring.
6. Experimental design: time-based splits, metrics, baselines, stability tests.
7. Results: RQ1 to RQ4 in order.
8. Trustworthy AI and responsible computing discussion (see below).
9. Limitations and threats to validity.
10. Conclusion and future work.
11. References.

### How the Trustworthy AI and responsible computing angle is argued
- **Explainability:** SHAP (global, local, dependence, grouped) cross-checked with permutation importance and Random Forest impurity importance; transparent baselines (HHI, shares, PPML gravity) reported next to the black-box model, following the argument of [31]; explanation evaluation is functionally grounded in the sense of [32] (stability, consistency), since no human study is planned.
- **Robustness:** stability of SHAP rankings across time-based folds and random seeds; sensitivity to the cumulative-data treatment, outlier handling and top-N market definitions; leave-one-destination-out check inspired by the country-held-out idea in [19].
- **Fairness and data-quality transparency:** fairness here means that small or low-income destinations are not hidden by value-weighted metrics. The plan reports unweighted and weighted results, documents missing versus zero values, revisions, country-name harmonisation and excluded aggregates, and publishes the data dictionary.
- **Limitations and honest claims:** no causal claims (association only), no policy counterfactuals from ML [13], uncertainty from repeated runs and bootstrap intervals, explicit external-data caveats, and a statement of what the EPB data cannot show.
- **Responsible computing:** reproducible code and environment, fixed seeds, versioned data, and a checklist in the paper's appendix.

## 10. Work plan and timeline (indicative; dates not committed)
| Phase | Duration | Output |
|---|---|---|
| 0. Environment (Python install, repo) | Week 1 | Working environment, data inventory |
| 1. Parse and validate EPB files | Weeks 2-4 | Long table, validation report |
| 2. Cleaning and cube construction | Weeks 4-6 | Destination x product x year cube |
| 3. Concentration and diversification metrics | Weeks 6-8 | RQ1 and RQ2 tables and figures |
| 4. External covariates and features | Weeks 7-9 | Merged feature table (external sources labelled) |
| 5. Clustering and market scoring | Weeks 9-11 | RQ3 results |
| 6. Models, gravity benchmark, SHAP | Weeks 10-14 | RQ4 results, stability checks |
| 7. Writing and internal review | Weeks 14-18 | Draft paper |
| 8. Revision and submission | Weeks 18-20 | Final manuscript |

## 11. Risks and mitigation
| Risk | Mitigation |
|---|---|
| Older .xls layout differs from the inspected .xlsx | Inspect samples from each period early; write layout-specific parsers; log failures |
| Python not installed on the author's machine | Install Python first (Step 0); fall back to a cloud notebook if needed |
| Cumulative July-start releases and revisions produce negatives | De-cumulate with flags; use annual or fiscal-year-to-date totals where monthly is unreliable |
| Parts _01.._06 may overlap or be incomplete | Check part coverage and duplicates before aggregating |
| External covariates (GDP, distance, tariffs, agreements, LDC and GSP status, exchange rates) not in data | Use World Bank WDI, CEPII gravity data, WTO sources; label as external; run models with and without them |
| Country-level RCA needs world totals (external) | Use RCA only where an external world export source is added; otherwise report shares |
| Few time points per destination | Pool destinations in panel models; time-based CV; report uncertainty |
| SHAP unstable with correlated features | Grouped SHAP, permutation importance, stability across folds |
| Overclaiming novelty | Repeat Scholar queries and update the review before submission |
| Latest fiscal-year files are partial | Exclude partial years from training or treat them separately and say so |

## 12. Future scope
- Product-destination link prediction (graph models such as [17]) once a baseline is established.
- Monthly or in-year nowcasting using the cumulative releases.
- Add imports or partner-side data to analyse bilateral balance.
- Scenario analysis of LDC graduation using the destination model, with causal methods and external tariff data (building on [40]).
- Cross-country comparison with other LDC-graduating economies.

## 13. Threats to validity
- **Construct validity:** export value in US$ nominal terms mixes price and volume; quantity is not verified in the files. HHI depends on how destinations and aggregates are defined.
- **Internal validity:** associations from RF and SHAP are not causal; omitted variables (policy changes, shocks) may drive results.
- **External validity:** results apply to Bangladesh and to the period covered; they should not be generalised to other countries.
- **Data validity:** cumulative releases, revisions, HS version changes, country-name changes, re-exports through hubs (destination may not equal final consumer; not examined), and partial latest-year files.
- **Statistical validity:** small number of years; temporal dependence; model and hyperparameter selection must be done only on training periods.
- **Explanation validity:** SHAP explains the model, not the world; correlated features can split or misattribute credit [28, 34].
- **Literature validity:** the review is mostly abstract-level and the Scholar searches have not been run.
