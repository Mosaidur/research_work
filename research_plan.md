# Master Research Plan

Topic: Bangladesh country-wise / HS-product-level export analysis and forecasting (EPB data, FY2010-11 to FY2026-27).

## Step-by-step process
1. **Repository + data**: git repo linked, raw EPB country-wise export files stored in `data/raw/` (230 files, .xls/.xlsx).
2. **Literature collection** (order: Q1 -> Q2 -> Q3 -> Q4 -> Conference -> Review -> Article; within each, 2026 -> 2025 -> 2024 -> 2023 -> 2022 -> 2021).
   - Google Scholar cannot be scraped automatically (CAPTCHA / terms), so papers are found via web search of publisher, DOAJ, RePEc, arXiv, etc. Scholar links can be added manually.
3. **Per-paper record** (`papers/<tier>/<year>_<author>_<slug>/paper_info.md`): title, authors, venue, quartile/conference quality, paper type, clickable link, abstract (paraphrased), methodology, specific models, dataset, results, gap, our contribution (bullets), novelty, future scope, how to apply.
   - Fields not visible (e.g. paper only abstract-accessible) are marked `Not accessed / not stated`. Nothing is invented.
4. **Per-paper plan** (`research_plan.md` in each folder): how to adapt that paper to our dataset.
5. **Index**: `papers/INDEX.md` lists every paper with a link.
6. **Implementation plan**: `IMPLEMENTATION_PLAN.md` - dataset profile, preprocessing, gaps, contributions, novelty, modelling and evaluation plan.
7. **Target**: 50-60 papers. Current count is tracked in `papers/INDEX.md`.
8. **Publish**: commit and push to GitHub (remote URL required from the owner).
