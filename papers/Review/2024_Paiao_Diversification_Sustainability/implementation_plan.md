# Implementation plan: Paiao Junior and Ferraz (2024), Economic diversification and sustainable growth (SLR + bibliometrics)

**Basis: ABSTRACT/METADATA ONLY** (repository record). Known: PRISMA-based systematic review plus bibliometric analysis of Web of Science records 1994-2023; findings on growth, ambiguous environmental effects, human capital. Record count, variables and country groups are unseen; flagged [FULL-TEXT].

## 1. Goal of using this item in our study
- Template for the search protocol and PRISMA flow of our own systematic literature review on export forecasting and diversification.
- Justify why diversification monitoring matters for Bangladesh (introduction and discussion).
- Provide diversification measures and country-group framing, and a theme list for the policy section.

## 2. Data required & mapping to EPB fields
- For the review part: bibliographic exports (WoS/Scopus: title, abstract, keywords, year, source, DOI), not EPB.
- For measures part: EPB country x HS annual values to compute concentration indices (HHI, Theil, entropy) as ex-ante tracking indicators.
- Optional external: energy/environmental intensity of export baskets (listed as future scope in paper_info), needs HS-level emission factors from other sources.

## 3. Preprocessing specific to the method
- Bibliographic: deduplicate by DOI/title, normalise keywords, record screening decisions with reasons.
- EPB: annual aggregation, HS harmonisation, minimum-value threshold, consistent classification level.

## 4. Implementation steps
1. Read the paper's methods section [FULL-TEXT]; copy its search string, databases, time window, inclusion/exclusion criteria, PRISMA numbers.
2. Adapt the protocol to our topic: concepts (export OR trade) AND (forecast* OR predict* OR nowcast*) AND (Bangladesh OR "developing countr*" OR HS OR "product-level") plus diversification block.
3. Run searches in Scopus and WoS; export records; log date and counts.
4. Screen titles/abstracts then full texts in a spreadsheet; two-pass with a second reviewer if available; draw PRISMA diagram.
5. Code studies by method, level (aggregate/country/HS), region, metric, to identify gaps.
6. Optional bibliometric mapping (keyword co-occurrence) to mirror the paper.
7. Compute diversification indices from EPB and plot trends.
8. Write policy-theme mapping from the paper's themes to our findings.

## 5. Validation design
- Review: pilot the search on known seed papers in our collection (all papers in papers/ should be retrieved or explained); inter-rater agreement (Cohen's kappa) on a sample.
- Indices: sensitivity to HS level and thresholds; compare against published concentration figures (ADB 2024).
- Document date of search for reproducibility.

## 6. Libraries/tools
Zotero or Rayyan for screening; Excel/CSV coding sheet; bibliometrix (R) or VOSviewer; pandas for index computation; matplotlib; PRISMA flow-diagram template.

## 7. Risks & data limitations
- Abstract-only: criteria and counts unknown, so we should not copy numbers.
- Review is outcome-focused (growth, sustainability), not prediction (inferred), so its protocol needs adaptation.
- Database access (Scopus/WoS licences) may be limited.
- Environmental extension needs data we do not hold.

## 8. Effort estimate & deliverables
- Reading methods: 0.5-1 day. Search protocol and runs: 1.5 days. Screening (depends on yield): 4-6 days. Coding and synthesis: 2 days. Index computation: 1.5 days. Total about 10-12 days.
- Deliverables: registered protocol document, screening sheet, PRISMA diagram, coded evidence table, index plots, policy theme paragraph.

## 9. What to confirm in the full text
- Search string, database, filters, final record count, PRISMA stages.
- Variables, methods and country groups identified; which are relevant to export baskets.
- Identified gaps and future directions.
- Journal quartile; any explicit treatment of forecasting or Bangladesh.
