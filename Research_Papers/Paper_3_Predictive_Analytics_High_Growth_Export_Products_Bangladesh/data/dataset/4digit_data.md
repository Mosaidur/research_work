# 4-digit data (HS headings)

| Item | Specification |
|---|---|
| Output table | `hs4_annual.csv` (also `.parquet`) |
| Unit | HS heading x fiscal year |
| Source | `4 Digit` sheets where available; otherwise derived from `Country Details` |
| Key columns | `fy_start`, `fy_label`, `hs4` (text), `hs2`, `description`, `value_usd`, `n_markets`, `release_used`, `is_full_year` |
| Approximate size | Hundreds of headings x 13 to 14 years: low thousands of rows |
| Role in the paper | Aggregation-sensitivity analysis, comparison with literature that uses 4-digit data ([26], [27] in the original list) |
| Checks | Sum of headings within a chapter equals the chapter value; reclassification flags at HS edition changes |
| Status | Specification only. Table is generated in processing Phase 3. |
