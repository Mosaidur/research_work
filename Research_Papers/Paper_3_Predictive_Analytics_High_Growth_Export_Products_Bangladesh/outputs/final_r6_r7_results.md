# Stages R6 and R7: what drives the scores, and the ranked list for FY2025-26

Source: Kaggle live session, 2026-12-10, `code/kaggle/nb18_r6_r7.py` (R6 part ran as written; the R7 part was rerun in a corrected cell, see Notes). Output saved on Kaggle: `r7_ranking_fy2025.csv` (top 100). Numbers were read from screenshots. Not a saved version.

## R6: SHAP (LightGBM, rich set, trained on all labelled origins, explained on origin 2023, 1,005 rows)

Mean absolute SHAP values, top features as far as read from the output (the first rows of the table were partly cut off in my screenshots, so the first two values are approximate):

| Feature | Mean abs SHAP | Meaning |
|---|---|---|
| rank_in_ch | about 0.13 | size rank of the product inside its HS chapter |
| mk_new_share | 0.1205 | share of the latest year's exports going to newly entered markets |
| age | 0.0948 | years since first export |
| mk_new_n | 0.0700 | number of newly entered markets |
| p4_g_peers | 0.0686 | growth of the other products in the same HS-4 group |
| lv | 0.0635 | log export value |
| g3 | 0.0633 | growth three years back |
| macro | 0.0561 | total export growth that year |
| ch_hg_rate | 0.0538 | past high-growth rate of the chapter |
| cagr3 | 0.0532 | 3-year growth |
| mk_hhi_chg | 0.0523 | change in market concentration |
| share | 0.0509 | share of total exports |
| n_markets | 0.0465 | number of destination markets |
| g1 | 0.0435 | last-year growth |
| cv5 | 0.0415 | volatility over 5 years |

Share of total SHAP by feature group: market 0.297, momentum 0.231, size 0.211, peers 0.123, age 0.065, macro 0.038, chapter dummies 0.035.

Reading: no single feature dominates. Market-structure features (new markets, concentration) carry the largest share, then growth history and size. Macro carries 4%, consistent with the ablation (stage 8). Age and chapter-level features appear high, but the pruned set without age, npos5 and ch_growth did as well or slightly better in R1, so they add little out of sample. SHAP shows what the model uses, not what causes growth.

Partial dependence (mean predicted probability when one feature is set to the 10th, 30th, 50th, 70th, 90th percentile, origin 2023 rows):

| Feature | Values | Mean predicted probability |
|---|---|---|
| rank_in_ch | 0.458, 0.762, 0.881, 0.943, 0.99 | 0.231, 0.232, 0.209, 0.199, 0.196 |
| mk_new_share | 0, 0, 0.003, 0.022, 0.181 | 0.193, 0.193, 0.213, 0.232, 0.234 |
| age | 9, 13, 13, 13, 13 | 0.237, 0.213, 0.213, 0.213, 0.213 |
| mk_new_n | 0, 1, 2, 5, 9 | 0.208, 0.207, 0.207, 0.237, 0.238 |

The effects are small (a few percentage points on a base of about 0.21 to 0.23): larger products inside their chapter are slightly less likely to be fast growers, and products that recently entered new markets slightly more likely.

## R6: stability and track record (rank average of ridge, CatBoost, LightGBM, rich set)

- Precision in the top 50 as a multiple of the base rate by test origin: 2017 0.91, 2018 0.79, 2019 1.69, 2020 1.81, 2021 1.25, 2022 1.46, 2023 1.29; mean 1.313. In two of the seven years the top 50 did no better than a random pick.
- Overlap of the top-50 lists between consecutive years (Jaccard): 0.33, 0.28, 0.19, 0.15, 0.19, 0.18; mean 0.22. The lists change a lot from year to year.
- Share of each year's top 50 shared between models: ridge and CatBoost 0.50, ridge and LightGBM 0.43, CatBoost and LightGBM 0.69. The models agree only partly on which products to pick.

## R7: ranked list for the latest origin (FY2025-26 to FY2027-28)

1,059 eligible products (at least US$100,000 in FY2025-26, at least 3 years of exports, positive previous year). Models trained on all labelled origins. Ranking: rank average of ridge (C 0.05), CatBoost (5 seeds) and LightGBM (5 seeds). The top 100 are saved on Kaggle. Predicted event: at least 20% a year growth to FY2027-28, never below the FY2025-26 value.

Top 25 as read from the output (code, description, value in US$ million, last-year growth, predicted probabilities for ridge / CatBoost / LightGBM, share of the 10 seed runs that put it in the top 50):

| Code | Description | Value 2025-26 (US$m) | Last-year growth | Ridge | CatBoost | LightGBM | Share of runs in top 50 |
|---|---|---|---|---|---|---|---|
| 61151000 | Graduated compression hosiery | 0.36 | -71% | 0.443 | 0.443 | 0.485 | 1.0 |
| 62045100 | Skirts and divided skirts of wool | 0.23 | -79% | 0.431 | 0.437 | 0.517 | 1.0 |
| 61121900 | Track-suits of other textiles | 1.28 | -48% | 0.439 | 0.413 | 0.545 | 1.0 |
| 42032100 | Gloves, mittens and mitts for use in sports | 0.76 | -35% | 0.487 | 0.400 | 0.460 | 1.0 |
| 42023900 | Articles normally carried in the pocket | 0.94 | -61% | 0.501 | 0.390 | 0.469 | 1.0 |
| 61041300 | Women's or girls' suits of synthetic fibres | 0.79 | -60% | 0.429 | 0.420 | 0.473 | 1.0 |
| 62032300 | Men's or boys' ensembles of synthetic fibres | 0.28 | -46% | 0.401 | 0.438 | 0.578 | 1.0 |
| 62142000 | Shawls, scarves, mufflers, mantillas | 0.19 | -53% | 0.405 | 0.415 | 0.545 | 1.0 |
| 61045100 | Skirts and divided skirts of wool | 0.52 | -55% | 0.440 | 0.380 | 0.517 | 1.0 |
| 61081900 | Women's or girls' slips, etc. | 1.02 | -56% | 0.426 | 0.392 | 0.502 | 1.0 |
| 62041200 | Women's or girls' suits of cotton | 1.45 | -60% | 0.407 | 0.410 | 0.438 | 1.0 |
| 61159900 | Hosiery and footwear without soles | 0.65 | +41% | 0.440 | 0.360 | 0.438 | 1.0 |
| 62022000 | (women's or girls' anoraks, wind-jackets) | 2.29 | -57% | 0.397 | 0.415 | 0.432 | 1.0 |
| 61122000 | Ski suits | 1.35 | -87% | 0.432 | 0.363 | 0.412 | 1.0 |
| 62072900 | Men's or boys' nightshirts | 1.27 | -22% | 0.395 | 0.374 | 0.424 | 0.9 |

The remaining ten rows of the top 25 (62012000, 10063019 rice, 52111100 unbleached plain cotton woven fabric, 61101900, 62031100, 62031900, 62081100, 62042100, 61042900, 62032900) were read from the screen only partly and are in the Kaggle CSV. The share-of-runs and predicted-probability values in the table above were read from partly wrapped lines; check against the CSV before quoting.

Mean predicted probability of the top 50: ridge 0.400, CatBoost 0.364, LightGBM 0.413; across all eligible products 0.235, 0.218, 0.217. Products in the top 50 in all 10 seed runs: 21; in at least half of them: 47.

## Reading of the list (important)

- The top of the list is dominated by small products (US$0.2 to 2.3 million) in garments and accessories (HS 61, 62, 42) that fell sharply last year (about -35% to -87% in most cases). The models are, in effect, picking small products that dropped and may rebound. A rebound from a low base that returns to the earlier level counts as growth under the label, but it is not the same as a new export line becoming established, so the list must not be described as "emerging winners". Large established products do not appear near the top.
- The predicted probabilities are over-dispersed (see R5b: negative Brier skill). A value of 0.44 does not mean a 44% chance; read it as a rank. The track record gives a precision of about 1.3 times the base rate in the top 50 on average, with two weak years.
- Only 21 of the top 50 are stable across seeds, and the top-50 lists differ strongly from one year to the next (Jaccard 0.22), so any single list is a short list for further analysis, not a forecast.

## Notes

- The first R6/R7 run failed in the ranking step because earlier notebook cells had overwritten two names used by the feature function (the market array `M` and the helper `grp`, which my SHAP code had redefined as a dict) and the table dictionary `out`. I restored `M`, and the R7 part was rerun in a separate cell using `long8` for descriptions. The R6 results above come from the first run and were not affected. The same overwrites affect only interactive state; the script file `nb18_r6_r7.py` still uses the name `grp` for the feature groups and `out[8]` for descriptions and must be corrected before the saved-version run (task B10.2).
- The description for 61151000 and others was truncated to 34 characters in the output.
