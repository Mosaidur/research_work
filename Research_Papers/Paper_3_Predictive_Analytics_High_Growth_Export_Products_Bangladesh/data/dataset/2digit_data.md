# 2-digit data (HS chapters)

| Item | Specification |
|---|---|
| Output table | `hs2_annual.csv` (also `.parquet`) |
| Unit | HS chapter (01 to 97, subset present in Bangladesh exports) x fiscal year |
| Source | `2 Digit` sheets where available; otherwise derived from `Country Details` |
| Key columns | `fy_start`, `fy_label`, `hs2` (text), `description`, `value_usd`, `n_markets`, `release_used`, `is_full_year` |
| Approximate size | Tens of chapters x 13 to 14 years: a few hundred rows |
| Role in the paper | Sector context (share of garment chapters 61 and 62), concentration indices, chapter-level growth summaries, grouping variable for results |
| Checks | Sum of chapters equals the grand total of the release; chapters 61 and 62 dominate as expected |
| Status | Specification only. Table is generated in processing Phase 3. |
