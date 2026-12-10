# Stage R0: panel, label and leakage checks (final-run plan)

Source: Kaggle notebook `notebook92e433c5f9`, cells nb13 (`code/kaggle/nb13_r0_panel_checks.py`) and the first part of nb07 (rich features, leakage test), interactive session, 2026-12-10. Not a saved version.

## Results

| Check | Result |
|---|---|
| Panel | 5,347 HS-8 codes x 15 fiscal years (2011 to 2025) |
| Totals by year (US$ bn) | 24.23, 26.93, 30.06, 31.08, 34.11, 34.66, 36.67, 40.54, 33.67, 38.76, 52.08, 46.43, 44.47, 48.28, 48.00 |
| Label rule in kernel | base US$100,000, growth 20%, horizon 2 |
| Modelling rows | 9,565 (origins 2013 to 2023), no duplicate (code, origin) |
| Overall prevalence | 0.2368 |
| Prevalence by origin | 2013 0.248, 2014 0.297, 2015 0.212, 2016 0.222, 2017 0.199, 2018 0.153, 2019 0.367, 2020 0.276, 2021 0.208, 2022 0.233, 2023 0.202 |
| Rows by origin | 706, 795, 849, 909, 790, 819, 839, 911, 976, 966, 1,005 |
| Missing values, base features | cagr3 14.9%, g2 4.3%, vol 4.3%, slope 1.9%, others 0% |
| Leakage, base features (replace all data after the origin with random values; features must not change) | PASS for every origin |
| Label recomputed independently from raw values | PASS |
| Rich features | 22 built on 240 destination markets, 252,935 country-product rows matched; leakage test PASS for every origin |

Note: the year totals include FY2022-23 = US$46.43bn from the parsed file. This has not yet been checked against a published EPB figure (open item).

## Reading

- The panel, the label and both feature sets pass the leakage and recomputation tests. The final runs can proceed on these definitions.
- Prevalence moves from 0.153 (origin 2018) to 0.367 (2019). The 2019 origin has the label window FY2019-20 and FY2020-21, i.e. the COVID rebound; 2018 has the FY2018-19 and FY2019-20 window. The test-origin spread therefore reflects real shocks, which is why lift (not raw PR-AUC) is the primary metric.
- Not repeated here: region and exchange-rate tables (excluded from the main model after stage 4).

## Next

R1: full model ladder on the base, rich and pruned sets with 5 seeds and the wider grid, split by model family to stay within short live-session runs.
