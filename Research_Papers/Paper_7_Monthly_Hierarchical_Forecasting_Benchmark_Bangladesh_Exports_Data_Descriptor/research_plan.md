# Research Plan: A Monthly Hierarchical Forecasting Benchmark for Bangladesh's Exports: De-cumulated Country-by-HS Series with Release Vintages and Baseline Results

Type: dataset / benchmark data descriptor with baseline experiments (Paper 7). Status: planning, 6 December 2026. Everything about the EPB files beyond file names and one inspected .xlsx workbook is an assumption until parsing (Implementation Plan Steps 1 to 4).

## 1. Target journal(s) and fit

| Rank | Venue | Why | Verified requirements (from searches, 6 Dec 2026) | Quartile |
|---|---|---|---|---|
| Primary | Scientific Data (Springer Nature) | Data Descriptor article type for curated or derived datasets with technical validation | Dataset descriptions are its main article type; data must sit in a public repository before submission and be publicly available if accepted; reviewers judge soundness and original contribution, not impact; no separate "benchmark" type, benchmark-style sets are published as ordinary Data Descriptors; typically at most three figures. Pages on nature.com redirected to a login and were read only through search extracts; APC, word limit, licence rules: Not accessed / not stated | Q1 reported by an aggregator (Resurchify, SJR 1.867); claimed; verify on Scimago |
| Alternative 1 | International Journal of Forecasting | Forecasting protocol, baselines, reconciliation; M4, M5 and hierarchical papers appear there | Submission page extract says papers introducing new datasets and competitions are regularly considered; code and data requested as supplements; double-blind. No data-paper type found | Q1 reported by aggregators; claimed; verify |
| Alternative 2 | Data in Brief (Elsevier) | Low-barrier data article | Template language seen via search: mandatory public repository, title must name a dataset, describe data only (avoid study/results wording), a related research article that is peer-reviewed and at least accepted; co-submission possible. Official guide not read: verify | 2024 Scimago table reported as Q3 (SJR 0.198); claimed; verify. Does not meet a Q1 aim |
| Alternative 3 | NeurIPS Datasets and Benchmarks track (renamed Evaluations and Datasets for 2026 per search) | Benchmark culture; the Monash archive was published there | Dedicated hosting site, clear licence, code hosting, Croissant metadata in 2026 guidance | Conference; no quartile |

**Fit judgement.** Scientific Data accepts benchmark-style datasets only as Data Descriptors, so the paper must remain dataset-centred: baselines are evidence of usability (Technical Validation and Usage Notes), not the main claim. If the licence gate fails, the fallback is a forecasting-journal paper with a derived dataset (Section 9).

## 2. Motivation

- Forecasting research on Bangladesh exports mostly uses one aggregate or sector series, annual or at best quarterly, and releases neither data nor protocol (Akhter et al. 2024; Ali et al. 2025; Saeed et al. 2024; Roy et al. 2022, all abstract-level or short records in the repository).
- The EPB publishes country-wise export tables as cumulative July-start releases. By file names only, 230 files (131 .xls, 98 .xlsx, 1 .jpg, about 421 MB) cover FY2010-11 to a partial FY2026-27. These files can, in principle, yield monthly series by differencing consecutive cumulative releases, a full country by HS hierarchy and records of how the same period was reported in successive releases.
- Established benchmarks (Monash archive, M4, M5, GIFT-Eval, Australian tourism) lack trade hierarchies with vintages; vintage data sets (Real-Time Data Set, ALFRED) concern macro aggregates (Literature Review section 2). A public monthly hierarchical benchmark with vintages for a developing-economy exporter would let others test hierarchical, intermittent, short-history and real-time methods on common ground.

## 3. Problem statement

Researchers cannot reproducibly compare forecasting methods on Bangladesh's product-by-country exports because (a) the raw releases are cumulative, multi-format and in Bengali-labelled files, (b) there is no agreed monthly series construction (differencing creates negatives and gaps), (c) revisions between releases are undocumented, and (d) there is no common hierarchy, split or metric set. The problem is to construct and document such a dataset and to show with baselines that it is usable and informative.

## 4. Objectives

1. Establish which fiscal years can yield a complete monthly series and publish a coverage matrix.
2. Build monthly series by de-cumulation with explicit, documented rules for negatives, rounding and missing cut-offs.
3. Build a vintage table recording successive releases of the same period, after establishing whether parts _01 to _06 and multiple report ids are splits or revisions.
4. Build the hierarchy (total, country, HS-2, HS-4, HS-6, HS-8; grouped country by product) with a summing matrix and consistency checks.
5. Define a benchmark protocol: series selection, sparsity strata, horizons, rolling-origin splits, real-time versus final-vintage evaluation, metrics.
6. Provide baseline forecasts (seasonal naive, ETS, ARIMA, Croston/TSB, a LightGBM global model, optional N-BEATS or TFT, zero-shot Chronos or TimesFM) with bottom-up, top-down and MinT reconciliation.
7. Validate technically (re-accumulation test, parent-child coherence, totals against the summary sheet) and release data and code with a licence compatible with EPB terms.

## 5. Research questions

RQ1. How much does the de-cumulation method (and revision noise) change forecast accuracy compared with a cleaned reference series?
RQ2. Does evaluating on first-release versus final-vintage values change method rankings (real-time versus revised data)?
RQ3. Do zero-shot foundation models (Chronos, TimesFM) match tuned global ML (LightGBM) and classical methods on sparse export series, by sparsity class?
RQ4. Does forecast reconciliation (bottom-up, top-down, MinT) improve accuracy at each level, and does it help or hurt intermittent bottom series?
RQ5. How do accuracy and method ranking vary by level (country, HS-2, HS-4, HS-8), by horizon and by the COVID-19 period?

Hypotheses are stated as expectations to test, not claims: for example, reconciliation may help upper levels more than the sparse bottom; foundation models may be competitive at aggregate levels but weaker on intermittent HS-8 series. Neither is assumed.

## 6. Gap (evidence-linked)

- G1: No benchmark seen combines trade hierarchy, monthly frequency and release vintages (searches of Monash, M4, M5, GIFT-Eval, tourism, ALFRED, Real-Time Data Set, BACI; Literature Review section 2).
- G2: Bangladeshi export forecasting in the collection uses aggregates, mostly annual (Akhter et al. 2024; Ali et al. 2025), or quarterly at most (Roy et al. 2022); no data or protocol released.
- G3: The closest trade hierarchy study (Eckert et al. 2021, 13,118 Swiss series) is not, as far as the record shows, a released benchmark; its data release status is Not accessed / not stated.
- G4: Intermittent bottom levels are hard for reconciliation (Anderer and Li 2022; Turkmen et al. 2021); effect with about 130 monthly points is untested.
- G5: Foundation models (Chronos, TimesFM) have not been tested on short sparse export series in the abstracts read.
- G6: Real-time evaluation with vintages exists for US macro data (Real-Time Data Set, ALFRED), not for product-level trade.

## 7. Novelty and how to defend it

**Novelty claim (to be re-verified before submission).** To our knowledge, a first public monthly hierarchical forecasting benchmark with release vintages for the product-by-country exports of a developing economy, with a fixed protocol and baseline results.

**Defence.**
- Re-run the literature search (Scimago-visible journals, Scientific Data search, Zenodo, Kaggle, Hugging Face) in the month of submission and document queries.
- Show non-triviality: de-cumulation, vintage reconstruction and hierarchy are not reproducible by simply downloading annual or monthly aggregates.
- Show usefulness: baseline results with clear spread across methods and strata (any ranking is reported as found, not prejudged).
- Show reproducibility: code, checksums, tests, versioned release.

**Relationship to Paper 6 (harmonised annual country-by-HS panel descriptor).** Paper 6 and Paper 7 share a parsing and cleaning pipeline. To avoid salami-slicing:
- Paper 6 owns: parsing, country and HS harmonisation, concordances, the annual panel. Paper 7 cites it and summarises the pipeline in a short Methods paragraph only.
- Paper 7 owns: monthly de-cumulation, vintage table, hierarchy and summing matrix, evaluation protocol and baselines. None of these appears in Paper 6.
- Deposit the shared code once (a single versioned repository with a DOI) and cite it from both papers; the data records have different identifiers and files.
- State the dependency in the cover letter. If Paper 6 is not yet public when Paper 7 is submitted, deposit a preprint or the code and cite it; if Paper 6 is rejected, Paper 7 must stand alone with a fuller Methods section.
- Paper 6 status: Not accessed / not stated (its folder was empty at the time of writing).

## 8. Our contributions (planned)

- A documented method to convert EPB cumulative releases into monthly series, with a coverage matrix showing which months are recoverable and flags for unrecoverable or revised months.
- A release-vintage table that records successive releases of the same period (if the files confirm they exist) and a definition of revision.
- A country by HS hierarchy (HS-2, HS-4, HS-6, HS-8) with summing matrix and a grouped structure, plus consistency checks.
- A benchmark protocol: series selection (top-N countries by top-M chapters plus a sparse HS-8 stratum), ADI/CV2 strata, horizons, rolling-origin splits, real-time and final-vintage tracks, metrics.
- Baseline forecasts and reconciliation results with open code, answering RQ1 to RQ5.
- Usage notes on pitfalls: negatives, zeros, HS edition changes, COVID-19 and other regimes, foundation-model overlap.

## 9. Expected outcomes (expectations only; no numbers)

- A coverage matrix. Expectation: a monthly series for roughly 11 fiscal years (about 130 to 140 months) based on file names; the actual number may be smaller. Gap years may remain unrecoverable.
- A dataset of monthly series at several hierarchy levels, a vintage table (if revisions are present) and a data dictionary.
- Baseline results showing which families work better at which levels and sparsity classes. Expected qualitative patterns, to be tested: seasonal naive is hard to beat at aggregate levels; sparse bottom series need intermittent methods; reconciliation helps coherence and may help accuracy at some levels. No ranking is assumed.
- A statement of how much de-cumulation noise and first-versus-final vintage choices move accuracy (RQ1, RQ2).

## 10. Proposed paper organisation (Scientific Data Data Descriptor format)

Section names follow the Data Descriptor structure as commonly given in the template; confirm against the current template before drafting.

1. **Background and Summary.** EPB releases, why monthly hierarchical vintage data matter, existing benchmarks and the gap, what the dataset provides, relation to Paper 6.
2. **Methods.** Source files and inventory; parsing (summary, referring to Paper 6); de-cumulation rules; vintage construction; hierarchy and grouped structure; series selection and sparsity strata; protocol (splits, horizons, tracks); baseline models and reconciliation.
3. **Data Records.** Repository, files, formats, schema, identifiers, versions, licence, checksums.
4. **Technical Validation.** Re-accumulation test; coherence tests; totals versus summary sheet; optional mirror check; sparsity and negative statistics; baseline benchmark results with significance tests (Diebold-Mariano) and by level, horizon and stratum.
5. **Usage Notes.** How to load, how to use summing matrix, recommended splits and metrics, known limitations, how to cite, how to submit new methods to the benchmark.
6. **Code Availability.** Repository, DOI, environment file, tests, how to rerun.
7. References; Acknowledgements; Author contributions; Competing interests.

## 11. Licence/permission gate and ethics

- **Gate (go/no-go) before any public release:** confirm in writing or on the EPB portal what reuse and redistribution is allowed. The search found EPB pages (country-wise export tables by period) but no terms of use: **Not accessed / not stated**. Actions: look for a copyright or disclaimer link on epb.gov.bd; contact EPB or the Ministry of Commerce; keep the correspondence.
- **Decision tree.** (1) Redistribution allowed: release processed data with attribution. (2) Allowed only for aggregated or derived data: release aggregated levels or de-cumulated values without raw files. (3) Not allowed: release only code and a recipe to rebuild from EPB downloads, and re-scope to a methods or forecasting paper (International Journal of Forecasting), or a data article that points users to the source. Scientific Data requires public data on acceptance (search extract), so options 2 and 3 may change the venue.
- **Repository check.** The 421 MB raw data are already in the author's GitHub repository; its visibility is **not verified**. Check whether the repository is public now. If it is public and the licence is unclear, consider making it private until the gate is cleared.
- **Ethics.** The data are aggregate trade statistics with no personal data; no human-subject ethics review is expected, but an ethics and data statement is still required by some venues (Data in Brief makes it obligatory per the template extract).
- **Honest reporting.** Document all processing decisions; avoid presenting derived monthly values as official EPB monthly statistics.

## 12. Timeline (weeks; one researcher, part-time; to be adjusted)

| Weeks | Work |
|---|---|
| 1 | Step 0: licence gate enquiry; environment (conda or Colab, or R); repository privacy check |
| 2 to 3 | Steps 1 and 2: inventory, coverage matrix, parser (shared with Paper 6) |
| 4 | Step 3: de-cumulation and rules; first coverage and negative statistics |
| 5 | Step 4: vintage question (parts, r-numbers); vintage table |
| 6 | Step 5: hierarchy, summing matrix, series selection, ADI/CV2 strata |
| 7 | Step 6: protocol freeze (pre-register splits and metrics in the repository) |
| 8 to 10 | Step 7: baselines, reconciliation, foundation models |
| 11 | Step 8: technical validation |
| 12 to 13 | Steps 9 and 10: packaging, DOI deposit, code and tests |
| 14 to 16 | Step 11: manuscript writing, internal review |
| 17 | Submission |

Decision points: end of week 1 (licence), end of week 4 (are enough months recoverable?), end of week 5 (are there vintages?).

## 13. Risks and mitigation

| Risk | Effect | Mitigation |
|---|---|---|
| EPB licence unclear or restrictive | Cannot release data | Gate in week 1; derived or aggregated release; code-only fallback; switch venue |
| Months unrecoverable (FY2010-11, FY2013-14, FY2022-23 gaps) | Shorter series | Only include fiscal years with all cumulative cut-offs; document coverage matrix; no imputation in the core dataset |
| Too few monthly points (about 130) | Weak deep models, wide intervals | Make this an explicit design feature; global models; report that deep models are optional; fewer long horizons |
| Revisions create negative monthly values | Invalid series | Documented rules: flag, keep raw differences and a clipped version, never silently clip |
| Parts _01 to _06 misread (splits versus revisions) | Wrong vintages or double counting | Test on a sample before building; compare totals across parts |
| Very sparse HS-8 series | Metrics unstable | Stratify by ADI/CV2; use scaled metrics and probabilistic scores; separate sparse stratum |
| HS edition changes (HS2012, 2017 and 2022 assumed) | Broken bottom series | Document; use HS-6 concordance (shared with Paper 6); mark break dates; keep HS-8 as is with warnings |
| Foundation-model pretraining overlap | Biased zero-shot results | State risk; EPB monthly series unlikely in public pretraining but cannot be proven; Not accessed / not stated |
| Overlap with Paper 6 | Salami-slicing objection | Section 7 rules; shared code DOI; distinct data records |
| Python not installed, pip reportedly blocked | Delay | Conda or Miniforge installer, Google Colab, or R (forecast, fable, hts) |
| Reviewers see paper as method comparison | Rejection at Scientific Data | Keep dataset central; baselines in Technical Validation; consider International Journal of Forecasting |

## 14. Future scope

- Add quantity fields if they exist in the files (not verified).
- Add import-side or mirror data (UN Comtrade, BACI) for cross-checks and a bilateral extension.
- Extend with covariates (exchange rates, global demand indicators), as nowcasting studies suggest (Chinn et al. 2023).
- Add temporal hierarchies (monthly, quarterly, annual) and probabilistic reconciliation.
- Maintain the benchmark with yearly releases and a public leaderboard (as in GIFT-Eval's use of a hosted leaderboard).
- Link with Papers 1 to 5 of the portfolio (explainable HS-8 forecasting, diversification, high-growth products, concentration, decision support) as downstream users.

## 15. Threats to validity

- **Construct validity.** De-cumulated monthly values are derived, not official monthly statistics; revisions inside cumulative releases may contaminate them.
- **Internal validity.** Choice of splits and tuning can change rankings (TFB paper makes the same point); mitigate by fixing the protocol before running models and reporting sensitivity.
- **External validity.** One country, about 11 fiscal years, a few shocks (COVID-19, political disruption); results may not transfer to other exporters.
- **Statistical validity.** Many series, short history, correlated errors across hierarchy levels; use per-level aggregation, DM tests with care for dependence, and report intervals, not only point ranks.
- **Data quality.** Parsing errors across .xls and .xlsx layouts, Bengali period spellings, HS changes, unit or valuation changes; mitigate with tests and a re-accumulation check.
- **Leakage.** Using final vintages as inputs in a real-time track would leak; rules in the implementation plan, Step 6.
- **Selection.** Top-N countries and top-M chapters favour large series; the sparse stratum is added on purpose to counter this.
