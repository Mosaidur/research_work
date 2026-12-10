# 8-digit data (national tariff lines): robustness level

| Item | Specification |
|---|---|
| Output table | `hs8_annual.csv` (also `.parquet`); long country-level table `long_clean_annual.parquet` as the upstream |
| Unit | Tariff line x fiscal year (and, upstream, x destination country) |
| Source | `8 Digit` sheets (unrounded floats) and `Country Details` |
| Key columns | `fy_start`, `fy_label`, `hs8` (text), `hs6`, `description`, `value_usd`, `n_markets`, `release_used`, `is_full_year` |
| Approximate size | Several thousand lines x 13 to 14 years; the country-level upstream table is much larger (tens of thousands of country x product rows per year) |
| Role in the paper | Robustness check on finer product definitions; source for market-breadth features |
| Cautions | National tariff lines change more often than HS-6; expect artificial entries and exits |
| Checks | Sum over countries equals the product value; sum over HS-8 equals the HS-6 value |
| Status | Specification only. Table is generated in processing Phase 3. |
