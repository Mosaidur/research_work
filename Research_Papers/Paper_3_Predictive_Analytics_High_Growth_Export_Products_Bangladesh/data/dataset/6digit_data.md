# 6-digit data (HS subheadings): main analysis level

| Item | Specification |
|---|---|
| Output table | `hs6_annual.csv` (also `.parquet`) |
| Unit | HS-6 subheading x fiscal year |
| Source | `6 Digit` sheets where available; otherwise derived from `Country Details` |
| Key columns | `fy_start`, `fy_label`, `hs6` (text), `hs4`, `hs2`, `description`, `value_usd`, `n_markets`, `top_market_share`, `release_used`, `is_full_year`, `reclass_flag` |
| Approximate size | A few thousand products x 13 to 14 years; many products are present in few years (unbalanced panel) |
| Role in the paper | Main prediction target and feature base; HS-6 is internationally harmonised, which limits reclassification noise |
| Checks | Sum of HS-8 within each HS-6 equals the HS-6 value; HS-6 within heading equals the heading value; concordance applied across HS editions |
| Status | Specification only. Table is generated in processing Phase 3. |
