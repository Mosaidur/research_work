# Research Plan

## Title
AI-Driven Export Diversification and Product Competitiveness Analysis in Bangladesh: A Data-Driven Approach Using HS-8 Trade Statistics

## IEEE track
Track 2: Intelligent Data Systems, Language Intelligence, and Knowledge Computing. Fit: the paper turns raw, hierarchical, multi-year official trade statistics into structured knowledge (product groups, competitiveness profiles, opportunity rankings) with unsupervised and supervised learning. If the track is judged to emphasise language, the HS product descriptions could be used for an optional text-based product embedding (see Future scope); this is not part of the core design.

## Motivation
- Bangladesh's exports are described in the reviewed papers as heavily concentrated in ready-made garments (RMG). Examples: RMG above 80 percent of receipts (Rahman 2026, abstract); the EU and UK about 56 percent of merchandise exports in FY2023-24 (Kabir 2025, per search summary, to be verified). Policy papers (Ginting et al. 2025; Razzaque et al. 2024) call for diversification, particularly around LDC graduation in November 2026 (as given in Razzaque et al. 2025).
- The reviewed files show these statements as qualitative or sector-level. They do not show an HS-8 concentration analysis, product-level RCA, clustering of product export patterns or an ML ranking of diversification candidates for Bangladesh.
- The EPB country-wise files contain eight-digit tariff-line values by country and fiscal year, which is a granularity rarely used in the reviewed literature (most use SITC-4 or HS 4-6 digit world data).

## Problem statement
Policymakers and exporters lack a reproducible, data-driven picture of (a) how concentrated Bangladesh's export basket is at the product level, (b) which products are competitive, (c) which products behave alike, and (d) which products are plausible next-step diversification candidates. Existing Bangladesh studies are policy narratives or aggregate time-series work, and ML opportunity models in the literature are built on world data at coarser product levels.

## Objectives
1. Describe Bangladesh's export structure at HS-2, HS-4, HS-6 and HS-8 levels and identify the products that contribute most to the portfolio.
2. Measure export concentration over time with HHI (raw and normalised) and complementary measures (top-k share, optional Theil or Gini).
3. Measure product competitiveness with RCA (Balassa) where world data can be obtained, and with a documented fallback otherwise.
4. Group products by export-pattern features with K-Means and Hierarchical Clustering, and use PCA for structure and visualisation.
5. Train a Random Forest to rank products by diversification potential, with a time-based validation and simple baselines.
6. Produce a transparent diversification-opportunity score and a reproducible pipeline.

## Research questions
1. Which products contribute most to the export portfolio?
2. How diversified is the export basket, and how has concentration changed over time?
3. Which products show strong competitiveness?
4. Can clustering identify product groups with similar export patterns?
5. Which products have potential for future diversification?

## Research gap (evidence-linked)
- **G1. No HS-8 diversification measurement for Bangladesh in the reviewed files.** Ginting et al. (2025) and Razzaque et al. (2024) are policy-oriented (their files record no quantitative method or dataset); Rahman (2026) uses six sectors; Rasel and Acharjee (2025) is descriptive for one sector.
- **G2. Clustering of a national HS basket by export pattern is untested in the reviewed set.** Mealy et al. (2019) and Bottai et al. (2024) interpret complexity indices as clustering on world data; Damstrup et al. (2023) say product clusters need expert validation.
- **G3. ML opportunity models use world data at coarser levels.** Che et al. (2020) use SITC-4 (786 categories); Tacchella et al. (2021) about 5,053 products on COMTRADE; Albora and Zaccaria (2022) 1,233 HS4 products. A national HS-8 application with an interpretable ranking is not in the files.
- **G4. Interpretability and economic rationale.** Che et al. state recommendations lack economic rationale; Tacchella et al. note loss of interpretability for trees; Fessina et al. (2024) use RF importance (abstract-level reading).
- **G5. Evaluation risk.** Albora and Zaccaria report about 0.4 percent positives so accuracy and ROC-AUC mislead; Brummitt et al. report weak out-of-sample fit. A careful time-based and imbalance-aware design is needed.

## Novelty (how to defend)
- **Data novelty:** national EPB HS-8 data with a country dimension, not mirror world data. Defence: show the data dictionary and sample counts; state the limits (no quantity, no world totals).
- **Integration novelty:** one framework linking descriptive statistics, HHI, RCA, clustering and a supervised opportunity model for Bangladesh. Defence: position as applied integration, not a new algorithm. Do not claim to beat Fessina, Albora or Tacchella.
- **Interpretability:** cluster profiles and SHAP/permutation importances tied to economic features. Defence: report stability across seeds and validate with a domain check against known sectors (e.g. garments, leather, jute, pharmaceuticals), without inventing results.
- **Honest validation:** time-based hold-out with baselines (persistence of RCA > 1, growth-rank). Defence: report negative results if the model does not beat baselines.
- Potential reviewer objection: RCA without world data. Defence: explicit fallback, labelled differently ("relative specialisation index"), plus external-data route (see Risks).

## Our contributions
- A cleaned, documented HS-8 export panel for Bangladesh built from the EPB country-wise files (subject to parsing verification).
- A multi-level concentration profile (HHI, normalised HHI, top-k shares) across HS levels and years.
- A competitiveness assessment with Balassa RCA (if world data obtained) and a fallback specialisation index.
- Product groups from K-Means and Hierarchical Clustering, with PCA-based interpretation and stability checks.
- A Random Forest diversification-potential ranking evaluated on a time-based split with baselines, plus a transparent composite opportunity score.
- Open, reproducible code and data dictionary.

## Hypotheses and expected results / outcomes
Expectations only; none of these are results.
- **H1 (concentration):** The basket is highly concentrated at HS-2 level because of apparel chapters, with lower concentration at deeper levels. Expected outcome: HHI and top-k shares show whether this holds; direction of change over time is unknown.
- **H2 (competitiveness):** A small number of product groups outside apparel meet the RCA above 1 criterion. Expected outcome: a list that can be compared with sectors named in the literature (e.g. light engineering, leather, jute, pharmaceuticals, fish), without assuming the result.
- **H3 (clustering):** Products separate into a few groups by scale, growth and volatility features (for example a dominant stable group, a growing niche group and a sparse volatile long tail). Expected outcome: cluster validity indices will show whether structure exists; Mealy et al. warn that clusters may be weakly separated.
- **H4 (prediction):** Random Forest will rank next-period competitive or fast-growing products better than a persistence baseline, but the margin may be small because of data length and imbalance (cf. Brummitt et al.'s weak out-of-sample fit). Outcome may be negative and will be reported either way.
- **H5 (opportunity):** The composite score will highlight products with moderate current share, positive growth, and relatedness to existing strengths, to be checked qualitatively.

## Proposed IEEE-style paper organization
1. Abstract and keywords
2. Introduction (motivation, gap, contributions)
3. Related work (complexity and product space; diversification measurement; ML for diversification; Bangladesh context)
4. Data and preprocessing (EPB source, parsing, de-cumulation, harmonisation, external world data)
5. Methodology (indices: share, HHI, RCA, growth; features; K-Means, Hierarchical, PCA; Random Forest; opportunity score)
6. Experimental setup (splits, hyperparameters, baselines, metrics)
7. Results and discussion (answers to RQ1-RQ5, with figures and tables)
8. Threats to validity and limitations
9. Conclusion and future work
10. References

Figures expected: share by HS-2 chapter; HHI over time by level; Lorenz-type curve; RCA distribution; PCA biplot; dendrogram; silhouette curve; RF importance and SHAP summary; opportunity-ranking table.

## Work plan / timeline (12 weeks, adjustable)
| Weeks | Activity | Output |
|---|---|---|
| 1 | Environment setup, install Python and libraries, inventory of 230 files | Environment note, file inventory |
| 2-3 | Parsing and cleaning, validation of totals | Tidy long table, data dictionary |
| 3 | Obtain world export data (UN Comtrade, ITC TradeMap) or finalise fallback | World reference table |
| 4 | Panel construction and feature engineering | Product by year panel |
| 5 | EDA, HHI and RCA computation | Descriptive tables and figures |
| 6-7 | Clustering and PCA | Cluster profiles, validity tables |
| 8-9 | Random Forest, baselines, validation | Metrics, importances |
| 10 | Opportunity scoring and interpretation | Ranked list with caveats |
| 11 | Writing the paper | Full draft |
| 12 | Internal review, reproducibility check, submission | Final manuscript and repository |

## Risks and mitigation
| Risk | Mitigation |
|---|---|
| World export totals are not in the EPB files, so Balassa RCA cannot be computed from them alone | Obtain external data (UN Comtrade, ITC TradeMap) for world exports by HS-6 and world total; aggregate to HS-6 for RCA; otherwise use the fallback index and label it clearly |
| HS-8 codes are national tariff lines and differ from world HS-6 beyond six digits | Compute RCA at HS-6; use HS-8 for descriptive analysis and clustering |
| Parsing errors in the older .xls layout (not inspected) | Profile all files first; validate children sum to parent; log failures |
| Cumulative July-start releases and revisions | De-cumulate with rules and flag negatives; prefer full-year files for annual analysis |
| HS revisions across 2010-2026 | Use a concordance at HS-6 or limit to stable codes; report coverage |
| Tiny or intermittent product series | Minimum-history filters; sensitivity analysis |
| Class imbalance in the Random Forest target | Class weights, AUC-PR, F1, precision@k |
| No Python installed | Install Python or use a portable distribution; fallback to R or PowerShell for parsing only if needed |
| Weak signal or negative result | Report honestly; frame the contribution as a framework |

## Future scope
- Add product-space proximity and relatedness density (Hidalgo et al. 2007; Tacchella et al. 2021) using world data.
- Complexity indices (ECI, PCI, fitness) for Bangladesh for comparison with RCA.
- Destination-level diversification (market concentration) as a separate analysis (links to the sibling market-concentration paper).
- Text embeddings of HS descriptions for language-based product similarity (aligns with the language-intelligence part of the track).
- Matrix completion and graph models; forecasting integration with the sibling forecasting papers.
- Scenario analysis around LDC graduation.

## Threats to validity
- **Construct validity:** RCA depends on the world reference; the fallback index is not Balassa RCA. HHI at different HS levels is not comparable in absolute terms.
- **Internal validity:** parsing, de-cumulation and concordance can introduce errors; time-based split leaves a short test window; Random Forest importance can be biased toward high-cardinality or correlated features.
- **External validity:** a single country; results may not generalise.
- **Statistical conclusion validity:** cluster solutions are sensitive to scaling, k and seed; class imbalance affects metrics.
- **Data limits (verified vs not verified):** verified fields are country, HS code, description and value in US dollars. Not verified: quantity, monthly series, and the older .xls layout. Unit values and price effects cannot be separated if quantity is absent.
- **Literature limits:** most reviewed papers were read at abstract level, so claims about them are bounded by the files.
