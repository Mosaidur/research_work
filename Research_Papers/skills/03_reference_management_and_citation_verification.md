# 03 Reference Management and Citation Verification

**Use when:** assembling the reference list, converting citation styles, or doing the last check before submission.

## Rules

1. Every reference has a persistent identifier (DOI, arXiv ID or stable URL) recorded in the library file. If none exists, record the publisher page and access date.
2. Never cite from memory. Open the record, confirm authors, year, title, venue, volume, pages.
3. Never invent a reference, and never add a DOI you did not see. Leave the field empty rather than guess.
4. Keep one master library (BibTeX or CSV) per project. Generate the formatted list from it; do not hand-edit the formatted list.
5. Use a stable citation key: `firstauthorYEARkeyword` (for example `hidalgo2007product`).

## Verification pass (run before every submission)

| Check | Method |
|---|---|
| Existence | Resolve each DOI at doi.org or search the title in Crossref |
| Metadata | Compare authors, year, volume and pages with the publisher page |
| Support | Re-read the passage you cite; does it say what your sentence says? |
| Duplicates | Sort by title, look for preprint plus published version; cite the published one |
| Retractions | Search the title with "retraction" or check the publisher's notice |
| Style | Match the target journal (author-year or numbered) |
| In-text to list | Every in-text key is in the list and vice versa |

## Citation practice in the text

- Cite the one or two works that matter and say why; avoid bracket dumps of five or more.
- Cite primary sources for methods (the paper that introduced XGBoost, not a tutorial).
- Distinguish "reports" (what the authors found) from "shows" (what the evidence supports).
- Keep self-citation proportionate.

## Output

A `references.bib` (or CSV) plus a `reference_check_log.md` with one row per reference and the date it was verified.
