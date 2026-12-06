# Research Plan: A Harmonized Country-by-Product Panel of Bangladesh's Merchandise Exports (HS-2 to HS-8, FY2010-11 to FY2025-26): Construction, Validation and Reuse

Paper type: data descriptor (dataset paper). Planning stage. Nothing here is a result; all numbers below that look like results are hypothetical and labelled as such.

## 1. Target journal(s) and fit

| Rank | Journal | Fit | Status of facts |
|---|---|---|---|
| Primary | Scientific Data (Springer Nature) | Data Descriptor is its main article type; multidisciplinary; a 2025 economics trade descriptor was found, so economics data are in scope. Requires data in a public, community-recognised repository, deposited before peer review (private reviewer access until publication). Abstract capped at 170 words (per search summary). Does not take new-hypothesis tests or extensive insight analysis. | Quartile: claimed Q1; verify (Scimago not reachable). APC: a DOAJ listing shows up to 2390 EUR / 2690 USD / 2150 GBP, undated; check. Dataset licence rule: not stated in what was seen; check the guide. nature.com pages redirected to a login, so policy text came from search summaries. |
| Fallback 1 | Data in Brief (Elsevier) | Short data article; mandatory template; title must name the data; avoid words like results and conclusions; public repository deposit mandatory per a recent template. | One source says Q2; verify. APC reported as 530, 700 or 850 USD by different sources; check. |
| Fallback 2 | Data Science Journal (CODATA / Ubiquity Press) | Scope is research-data management and reuse; no data-paper type confirmed. Suits a pipeline and methods emphasis. | Quartile: Not accessed / not stated. APC: 350 GBP in a 2022 table; check. |
| Not recommended | GigaScience | Life-science and large-scale biomedical focus; no evidence economics data fit. | Not accessed / not stated. |

The licence gate (section 11) decides whether any of these is possible at all.

## 2. Motivation

Bangladesh's exports are concentrated and the country is graduating from LDC status, so product-by-destination detail matters for diversification, market-access and forecasting studies. The national source (EPB) publishes country-wise export files at up to 8-digit tariff lines, but as cumulative spreadsheets in two file formats, with hierarchy encoded in rows, with Bengali and English period labels, and with unclear revision rules. Researchers in the project collection mostly worked with aggregates, partner panels without product detail, or partners' import-side data (for example Razzaque et al., 2025, used Eurostat Comext HS-8 data). A documented, validated panel would remove repeated cleaning work and make the data citable.

## 3. Problem statement

There is no documented, harmonised, openly usable panel of Bangladesh's own country-by-product export records from the EPB source, and the raw files cannot be used for analysis without non-trivial parsing, de-duplication, calendar and classification harmonisation. It is also unknown whether EPB permits redistribution.

## 4. Objectives

1. Inventory and document the 230 raw files (coverage matrix, anomalies, formats).
2. Parse all files into one tidy long table with hierarchy levels HS-2, HS-4, HS-6 and HS-8, country, fiscal year and cumulative period.
3. Harmonise country identifiers, period labels, units and (at HS-6) product classification across HS editions; state exactly what is not harmonised.
4. Validate with explicit, reproducible checks and publish the results.
5. Release the panel (or the allowed subset), data dictionary, code and checksums in a trusted repository with a persistent identifier, under a licence EPB permits.

## 5. Data-descriptor research questions

- RQ1 Coverage: which fiscal years, periods, countries and product levels are present, and where are the gaps (for example FY2013-14, FY2022-23, FY2026-27 partial)?
- RQ2 Consistency: do parent and child values agree across HS levels, do country totals agree with the file's own summary sheet, and are cumulative releases mutually consistent?
- RQ3 Comparability: how many HS-8 codes persist across the whole period, and how many need a concordance at HS-6?
- RQ4 External plausibility: how do aggregate flows compare with an independent source (for example partners' import declarations in UN Comtrade at HS-6), recognising known mirror asymmetries?
- RQ5 Reusability: can an independent user rebuild the panel from the raw files with the released code and obtain identical checksums?

## 6. Gap (evidence-linked)

- Reconciled global datasets (BACI, Harvard Growth Lab) are HS-6, Comtrade-based and lag 12 to 18 months (Atlas page), so they do not give Bangladesh-national HS-8 detail.
- The Bangladesh studies in the collection use aggregates (Akhter et al., 2024; Saeed et al., 2024), HS-2 sums over top-10 destinations (Roy et al., 2022), partner panels without product (Joki, 2022; Dey, 2025), GTAP-type sector data (Raihan, 2022), or importer-side data (Razzaque et al., 2025). Most of these were read at abstract level, so this is a statement about what was seen.
- Concordance methods exist (Pierce and Schott, 2012; Van Beveren et al., 2012; WCO and UNSD tables) but I found no application to EPB releases.
- No EPB reuse licence was found.

## 7. Novelty, value and how to defend

Novelty is in documentation and data engineering, not in economic findings, which suits a data descriptor. Defence points: (a) national-source detail at tariff-line level that global datasets cannot give; (b) explicit separation of annual July-June values and de-cumulated sub-annual values with revision flags; (c) transparent validation with failures reported, not hidden; (d) provenance by file hash so every row traces to a source file; (e) a short demonstration of reuse (not a new-insight analysis) to show value without breaching the journal's scope. Anticipated referee objections: the data are an official release (answer: value-added structure and validation); licence (answer: documented permission); non-comparability across HS editions (answer: harmonise only at HS-6 and flag the rest); mirror asymmetry (answer: labelled as plausibility, not error).

## 8. Our contributions

- A file inventory and coverage matrix for 230 raw files.
- A parsing specification for .xls and .xlsx variants (assumptions to be confirmed on first profile).
- A tidy long panel keyed by fiscal year, cumulative period, country, HS code and level, with source-file provenance.
- A hierarchy table and a country table (ISO2, name variants).
- A validation suite (parent-child, country totals, cross-release, year-over-year, optional mirror comparison) with published reports.
- A data dictionary, README, licence statement, checksums, versioning and code.

## 9. Expected outcomes (expectations only, no numbers)

- A coverage matrix that exposes which periods exist and which are missing.
- Most parent-child checks are expected to pass within a rounding tolerance, with a minority of exceptions to be documented; the share is unknown until the data are profiled.
- Some HS-8 codes are expected to appear or disappear across years because of tariff-line changes; the count is unknown.
- Some negative de-cumulated values are possible where later releases revise earlier ones.
- A public record, or a documented derived release, with a DOI, if the licence gate is passed.

## 10. Proposed paper organisation (Scientific Data structure)

- **Title and abstract** (170 words per search summary): what the dataset is, years, levels, size, access.
- **Background and Summary:** why national HS-8 export data matter; limits of Comtrade-based sets; what is released; comparison table of existing datasets.
- **Methods:** source and collection (EPB portal, file naming, cumulative July-start structure); parsing; cleaning; harmonisation (countries, periods, HS-6 concordance); de-cumulation rules; versioning. Include a flow diagram of the pipeline.
- **Data Records:** repository, DOI, file list, formats (Parquet and CSV), schema and data dictionary table, size, licence.
- **Technical Validation:** the checks in the implementation plan with their pass rates (reported only after running); coverage matrix; mirror comparison if run; known limitations.
- **Usage Notes:** how to select annual versus de-cumulated values, handle HS changes, join with gravity covariates, example code, caveats on revisions and zero-versus-missing.
- **Code Availability:** public repository, release tag, environment file, instructions to rebuild from raw files.
- **Data Availability, Acknowledgements, Author contributions, Competing interests.**

## 11. Licence, permission gate and ethics

Go/no-go gate (before any public release and before submission):
1. Ask EPB in writing for redistribution terms. Search found no EPB terms of use; a data.gov.bd mirror shows licence not specified. Treat as unlicensed until confirmed.
2. Decision: if permitted, release the full panel under the confirmed licence. If only attribution or non-commercial reuse is allowed, check this against the target repository and journal rules. If not permitted, use a fallback: (a) release derived or aggregated data only (for example HS-6 annual values, if EPB agrees); (b) release code plus a download-and-parse pipeline and a schema, with no data; (c) pick a journal and route that accept restricted data, confirmed by the editors in advance.
3. Check the GitHub repository (Mosaidur/research_work) now: the 421 MB of raw EPB files were committed there. Confirm whether it is public, and whether EPB data may stay public. If public and EPB has not permitted redistribution, make the repository private or remove the files (git history needs cleaning; seek advice before rewriting history).
4. Ethics: aggregate trade statistics contain no personal data; no human-subjects approval is expected, but the journal's ethics statement is still needed.
5. Record in the paper exactly how permission was obtained.

## 12. Timeline (weeks; one researcher, part time)

| Weeks | Work |
|---|---|
| 1 | Licence request to EPB; check repository visibility; set up Python (conda or Colab) or R environment |
| 2-3 | File inventory, filename parser, coverage matrix, profile of .xlsx and .xls layouts |
| 4-6 | Parser for both formats, multi-part handling, first long table |
| 7-8 | Cleaning, duplicates and revisions, country and period harmonisation |
| 9-10 | HS-6 concordance, de-cumulation, tidy schema and data dictionary |
| 11-12 | Technical validation suite, optional Comtrade mirror comparison |
| 13 | Figures and summary statistics |
| 14 | Packaging, repository deposit (private link for reviewers), README, checksums |
| 15-16 | Draft paper; internal review; journal checklist |
| 17 | Submit (only if the gate is passed) |

Buffer of 3 to 4 weeks should be added for EPB reply time and revision rounds.

## 13. Risks and mitigation

| Risk | Mitigation |
|---|---|
| No redistribution permission | Gate in section 11; fallback releases |
| Raw files already in a possibly public repository | Check visibility now; follow section 11 item 3 |
| .xls layout differs from .xlsx | Profile early; format-specific parsers; unit tests on sample files |
| Cumulative reports; sub-annual de-cumulation gives negatives | Annual from July-June release; flag revisions; do not silently clip |
| HS edition changes (HS2012, HS2017, HS2022 assumed; verify) | Harmonise at HS-6 only with WCO tables; keep HS-8 source code |
| Mixed Bengali and English period labels, spelling variants | Controlled mapping table with manual review |
| Python not installed, pip reportedly blocked | Conda, Colab, R, or an installer |
| Journal rejects as not novel | Emphasise validation, provenance and reuse demonstration; consider Data in Brief fallback |

## 14. Future scope

Version 2 with new fiscal years; a monthly de-cumulated extension (links to Paper 7, the hierarchical forecasting benchmark); quantity fields if present in the files (not verified); linking to gravity covariates (CEPII) and tariff data; DOI-versioned releases.

## 15. Threats to validity

- Source validity: EPB values are as published; revisions and errors in the source cannot be fully detected.
- Parsing validity: assumptions about row layout may fail for some older files; mitigated by checks and tests.
- Cumulative design: sub-annual values depend on consistent release chains.
- Concordance: many-to-many HS mappings introduce approximation; flagged.
- External validation: mirror comparison is affected by CIF-FOB, re-exports and partner attribution, so differences are not errors.
- Selection: the file set in the folder may not be the full EPB release set (FY2013-14 and FY2022-23 have far fewer files than other years).
- Literature coverage: most of the 170 collection papers were read at abstract level; the gap claim reflects what was seen.
