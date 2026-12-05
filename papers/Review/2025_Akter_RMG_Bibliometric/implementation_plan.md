# Implementation plan: Akter, Nakamoto, Mahmud (2025), Bibliometric analysis of Bangladesh RMG research

**Basis: SEARCH-SNIPPET ONLY** (PDF fetched but text unreadable). Known: single-database (Web of Science) bibliometric mapping of publication trends, themes, collaboration, historiography; record count, tools and findings unknown. Everything about its keywords and results is flagged [FULL-TEXT].

## 1. Goal of using this item in our study
- Cite to position RMG research and to argue (to be verified) that quantitative export forecasting is sparse relative to qualitative themes.
- Borrow its keyword set and database approach as a starting point for our own search protocol on Bangladesh export forecasting.
- Do not rely on it for any quantitative claim until read.

## 2. Data required & mapping to EPB fields
- Not EPB-based. Needs bibliographic exports from WoS and Scopus (title, abstract, author keywords, year, journal, affiliation, citations, DOI).
- Cross-link to EPB only conceptually: RMG themes map to HS chapters 61, 62 (and 63 etc. subject to confirmation) for later analyses.

## 3. Preprocessing specific to the method
- Deduplicate records across databases; harmonise author/keyword variants (e.g. garment/garments/apparel/RMG/ready-made garment).
- Classify each record into themes (labour, compliance, supply chain, environment, economics, forecasting/ML) using a codebook.
- Filter to exports/forecasting subset for gap analysis.

## 4. Implementation steps
1. Obtain readable full text (alternative download or author copy) and extract search string, WoS fields, counts, tools [FULL-TEXT].
2. Draft our protocol: RMG block (Bangladesh AND (garment* OR apparel OR RMG OR "ready-made")) AND forecasting block (forecast* OR predict* OR nowcast* OR "time series" OR "machine learning") AND export/trade block.
3. Run in Scopus and WoS; export and record date and hit counts.
4. Screen using inclusion criteria: Bangladesh scope, quantitative export/trade modelling, 2000 onward, English; exclude purely qualitative or labour-only.
5. Code retained studies: data, level (aggregate/HS/country), method, horizon, metric.
6. Run bibliometric mapping (keyword co-occurrence, publication trend) and compare theme shares with the paper.
7. Summarise gaps (country-wise, HS-level, ML) in a table for the introduction.

## 5. Validation design
- Seed-set recall test: protocol must retrieve the known related papers in papers/ folders.
- Second-rater screening on 20% sample; report agreement.
- Compare our theme counts with the paper's reported ones if comparable; document differences in database and dates.

## 6. Libraries/tools
Zotero/Rayyan; bibliometrix/biblioshiny (R) or VOSviewer; Python pandas for keyword counts; spreadsheet codebook.

## 7. Risks & data limitations
- Snippet-only access: findings, record count and tools unknown; possible misattribution risk.
- Single database (WoS) bias in the paper itself; Bangladeshi journals may be under-indexed.
- Bibliometric trends do not show forecasting accuracy or methods.
- Venue details (volume/pages, quality) unconfirmed.

## 8. Effort estimate & deliverables
- Obtaining and reading: 1 day. Protocol and searches: 1.5 days. Screening: 3-4 days. Coding and mapping: 2 days. Gap table and text: 1 day. Total about 8-9 days.
- Deliverables: search protocol, screening log, coded evidence table, co-occurrence figure, gap paragraph.

## 9. What to confirm in the full text
- Database, search string, date range, number of records, tools used.
- Identified themes and whether forecasting/exports appear as themes.
- Historiography and collaboration findings relevant to our introduction.
- Correct journal name, volume, pages, quartile/indexing, author first names.
