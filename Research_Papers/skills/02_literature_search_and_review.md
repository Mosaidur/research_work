# 02 Literature Search and Review

**Use when:** building the evidence base, writing the related-work section, or defending a novelty claim.

## Search protocol

1. Write the search log before searching: databases (Scopus, Web of Science, Google Scholar, RePEc/IDEAS, SSRN, arXiv, EconLit if available), date range, language, and exact strings.
2. Build strings from three concept blocks joined by AND, synonyms joined by OR:
   - Object: "export" OR "trade" AND ("product-level" OR "HS6" OR "commodity")
   - Task: "forecast*" OR "predict*" OR "growth" OR "diversification"
   - Method: "machine learning" OR "random forest" OR "gradient boosting" OR "XGBoost"
3. Add context blocks for the country or region (Bangladesh, South Asia, LDC graduation).
4. Run forward and backward citation chasing from the 5 best papers.
5. Record counts at each step (identified, screened, included) so the process can be shown as a flow diagram if a journal asks.

## Screening and extraction

- Include if the paper has a product, firm or country-level export target and a stated method. Exclude duplicates and papers without full text unless they are foundational.
- Extract into one table: citation, task, target, data, level of aggregation, method, validation scheme, metric, headline result, limitation, read depth (full text or abstract only).
- Mark abstract-only items honestly. Never describe the methods of a paper you only skimmed.

## Synthesis (what makes it a review rather than a list)

- Organise by theme or question, not by paper. Typical themes: targets, model families, evaluation quality, aggregation level, country context.
- For each theme state the consensus, the disagreement, and the weakest link in the evidence.
- End with a positioning paragraph: where this study sits and which gaps it addresses, linked to citation keys.
- Prefer the 25 to 35 papers that carry the argument over 80 that do not. Cite foundational work (original method papers) and the most recent strong work.

## Quality of sources

- Prefer peer-reviewed journals and flagship conferences; label preprints as such.
- Do not claim a journal quartile without checking Scimago or Journal Citation Reports for the relevant year.
- Keep a "not found" list: searches that returned nothing relevant are evidence for a gap.

## Red flags

- Citing a paper for a result you cannot find in its text.
- A synthesis that reads as a sequence of "Smith (2019) did X. Lee (2021) did Y."
- Claiming "first study" without a documented search.
