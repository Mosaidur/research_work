# Stage 4: richer features, region and exchange-rate features, Taka label

Source: Kaggle notebook `notebook92e433c5f9`, interactive (live) run of cells nb03, nb05, nb06, nb07, nb08 on 2026-12-10. All cells ran without errors. The saved-version (commit) runs 12, 13 and 14 never left the queue and were cancelled, so these numbers come from the live session, not from a versioned commit. Re-run as a commit before the paper quotes them.

Setup: HS-8 only, horizon 2, label = base >= US$100,000 and 2-year CAGR >= 20% and never below base within the horizon. Test origins 2017-2023 (7 origins), expanding window. Prevalence 0.234 for the US$ label, 0.279 for the Taka label. Columns: PR-AUC, AUC, precision@50, NDCG@50.

## 1. Richer features (22 market-structure and peer features)

New features (22): mk_hhi, mk_hhi_chg, mk_new_n, mk_new_share, mk_lost_n, mk_intensive_g, mk_dest_growth, mk_top_g, mk_top3_g, g3, accel, ratio_max3, since_peak, cv5, share_g, p6_g_peers, p6_share, p6_n, p4_g_peers, rank_in_ch, ch_hg_rate, p4_hg_rate.
Leakage test for the new features: PASS.

Feature set comparison (base = 28 + 2 missing flags, rich adds 22):

| Model | Set | PR-AUC | AUC | P@50 | NDCG@50 |
|---|---|---|---|---|---|
| C2 Logit | base | 0.267 | 0.535 | 0.316 | 0.334 |
| C2 Logit | rich | 0.271 | 0.542 | 0.331 | 0.331 |
| D1 Ridge | base | 0.266 | 0.537 | 0.326 | 0.324 |
| D1 Ridge | rich | 0.272 | 0.545 | 0.320 | 0.328 |
| D2 Lasso | base | 0.267 | 0.539 | 0.326 | 0.326 |
| D2 Lasso | rich | 0.274 | 0.545 | 0.323 | 0.329 |
| F1 Random forest | base | 0.259 | 0.538 | 0.253 | 0.251 |
| F1 Random forest | rich | 0.269 | 0.546 | 0.306 | 0.320 |
| F3 XGBoost | base | 0.265 | 0.537 | 0.276 | 0.287 |
| F3 XGBoost | rich | 0.265 | 0.534 | 0.303 | 0.311 |
| F4 LightGBM | base | 0.259 | 0.527 | 0.280 | 0.288 |
| F4 LightGBM | rich | 0.270 | 0.533 | 0.320 | 0.345 |
| G2 CatBoost | base | 0.265 | 0.542 | 0.281 | 0.291 |
| G2 CatBoost | rich | 0.273 | 0.546 | 0.306 | 0.313 |

Paired PR-AUC difference (rich minus base), mean over origins and number of origins where rich is better (of 7):

| Model | Mean | Origins better |
|---|---|---|
| C2 Logit | +0.0041 | 5 |
| D1 Ridge | +0.0060 | 4 |
| D2 Lasso | +0.0064 | 5 |
| F1 Random forest | +0.0103 | 5 |
| F3 XGBoost | +0.0003 | 3 |
| F4 LightGBM | +0.0110 | 5 |
| G2 CatBoost | +0.0079 | 4 |

Reading: rich features raise PR-AUC for all seven models, by 0.0003 to 0.011, with the biggest gain for tree models that were weakest at baseline (random forest, LightGBM). Precision@50 improves more for tree models (e.g. random forest 0.253 to 0.306, LightGBM 0.280 to 0.320). The gains are small compared with the year-to-year spread of PR-AUC (about 0.08), the origin win counts are only 3 to 5 of 7, and no significance test has been run. So this is a small, consistent-in-sign gain, not a demonstrated one. Base rate is 0.234, so PR-AUC near 0.27 is a lift of about 1.15x over chance.

Top 15 XGBoost importances (rich set, last training window): macro 0.049, rank_in_ch 0.046, n_markets 0.038, g1 0.036, mk_new_n 0.035, ratio_max3 0.029, p4_hg_rate 0.029, ch_growth 0.028, age 0.027, lv 0.027, share 0.026, npos5 0.024, ch_52 0.023, ch_hg_rate 0.023, mk_new_share 0.023. New market-structure and peer features (rank_in_ch, mk_new_n, ratio_max3, p4_hg_rate, ch_hg_rate, mk_new_share) appear in the top 15. Importances are spread thin (largest 0.049), which matches the weak signal.

## 2. Region and exchange-rate features (nb08)

Exchange rate source: World Bank PA.NUS.FCRF, Bangladesh, calendar-year averages; fiscal-year rate = mean of the two spanning calendar years; FY2025-26 uses CY2025 (approximation, see plan file).

Share of all exports by region (REGION CHECK): EU 0.445, UK 0.100, US 0.182, CA 0.032, ASIA 0.116, MENA 0.037, OTH 0.087.
Largest codes mapped to OTH: BL 0.0247, AU 0.0189, RU 0.0104, MX 0.0055, BR 0.0041, CH 0.0027, CL 0.0026, ZA 0.0026, NO 0.0024, NZ 0.0021, PE 0.0012, CO 0.001.
Check: the mapping covers 91% of export value. Note "BL" is 2.5% of exports in the source and is not a standard ISO country meaning here; its identity must be checked in the raw files before it is placed in a region. Australia (AU, 1.9%) and New Zealand sit in OTH by design.
New columns (15): rg_sh_ and rg_g_ for EU, UK, US, CA, ASIA, MENA, OTH, plus fx_chg. Leakage test for region features: PASS.

US$ label vs Taka label (counts of eligible product-origins n, positive rate under each, overlap):

| origin | n | prev US$ | prev Taka | both | US$ only | Taka only |
|---|---|---|---|---|---|---|
| 2013 | 706 | 0.248 | 0.251 | 175 | 0 | 2 |
| 2014 | 795 | 0.297 | 0.302 | 236 | 0 | 4 |
| 2015 | 849 | 0.212 | 0.227 | 180 | 0 | 13 |
| 2016 | 909 | 0.222 | 0.246 | 202 | 0 | 22 |
| 2017 | 790 | 0.199 | 0.209 | 157 | 0 | 8 |
| 2018 | 819 | 0.153 | 0.153 | 125 | 0 | 0 |
| 2019 | 839 | 0.367 | 0.380 | 308 | 0 | 11 |
| 2020 | 911 | 0.276 | 0.348 | 251 | 0 | 66 |
| 2021 | 976 | 0.208 | 0.293 | 203 | 0 | 83 |
| 2022 | 966 | 0.233 | 0.323 | 225 | 0 | 87 |
| 2023 | 1005 | 0.202 | 0.248 | 203 | 0 | 46 |

Reading: no product is high-growth in US$ and not in Taka; Taka only adds positives, mostly in 2020-2023 when the Taka lost value fastest. The Taka label is therefore a looser label driven by the currency, not by a different set of products.

Variant comparison (B = rich features; C = rich + region + fx; D = Taka label, base features, scored against the Taka label):

| Model | Variant | PR-AUC | AUC | P@50 | prevalence |
|---|---|---|---|---|---|
| C2 Logit | B rich | 0.271 | 0.542 | 0.326 | 0.234 |
| C2 Logit | C rich+region+fx | 0.272 | 0.546 | 0.311 | 0.234 |
| C2 Logit | D Taka label | 0.316 | 0.537 | 0.369 | 0.279 |
| D1 Ridge | B | 0.272 | 0.545 | 0.320 | 0.234 |
| D1 Ridge | C | 0.273 | 0.548 | 0.311 | 0.234 |
| D1 Ridge | D | 0.316 | 0.539 | 0.366 | 0.279 |
| D2 Lasso | B | 0.274 | 0.545 | 0.323 | 0.234 |
| D2 Lasso | C | 0.273 | 0.546 | 0.311 | 0.234 |
| D2 Lasso | D | 0.315 | 0.538 | 0.363 | 0.279 |
| F3 XGBoost | B | 0.265 | 0.534 | 0.303 | 0.234 |
| F3 XGBoost | C | 0.273 | 0.536 | 0.340 | 0.234 |
| F3 XGBoost | D | 0.314 | 0.535 | 0.366 | 0.279 |
| F4 LightGBM | B | 0.270 | 0.533 | 0.320 | 0.234 |
| F4 LightGBM | C | 0.270 | 0.540 | 0.306 | 0.234 |
| F4 LightGBM | D | 0.306 | 0.532 | 0.333 | 0.279 |
| G2 CatBoost | B | 0.273 | 0.546 | 0.306 | 0.234 |
| G2 CatBoost | C | 0.271 | 0.546 | 0.314 | 0.234 |
| G2 CatBoost | D | 0.308 | 0.537 | 0.324 | 0.279 |

Paired PR-AUC difference (C minus B, region + fx features), mean and origins better (of 7): C2 +0.0012 (4), D1 +0.0006 (3), D2 -0.0001 (4), F3 +0.0073 (4), F4 -0.0007 (3), G2 -0.0023 (4).
Top 15 XGBoost importances (all features): macro 0.042, rank_in_ch 0.038, n_markets 0.034, fx_chg 0.033, age 0.026, lv 0.024, ratio_max3 0.024, mk_new_n 0.022, mk_new_share 0.020, share 0.020, mk_lost_n 0.019, ch_growth 0.019, rg_sh_OTH 0.018, cv5 0.018, g1 0.018.

Reading:
- Region and exchange-rate features add nothing measurable: the differences are within +-0.008 and mixed in sign. Adding fx_chg ranks high in XGBoost importance (4th), which is consistent with a calendar-year proxy that varies by origin only, so the model can use it to learn year effects, not product behaviour. Do not present it as an economic finding.
- Taka-label PR-AUC (0.31) is higher than US$ PR-AUC (0.27) only because the base rate is higher (0.279 vs 0.234). Compare PR-AUC lift over prevalence: 0.316/0.279 = 1.13 for Taka and 0.272/0.234 = 1.16 for US$. The Taka label is not easier to predict.
- Decision (follows the plan): keep US$ as the main label and the rich feature set; drop region and exchange-rate features from the main model; report Taka label as a robustness table only.

## 3. Open issues

- Numbers come from a live session. Re-run as a versioned commit when the Kaggle queue allows.
- No significance tests (Diebold-Mariano, block bootstrap) yet. Differences of 0.001 to 0.01 are well inside the ~0.08 year-to-year spread.
- Region code "BL" (2.5% of exports) needs identification.
- Exchange rates are calendar-year-based approximations of fiscal-year averages.
- Overall signal is weak (lift about 1.15x). The label definition, HS edition code changes and label sensitivity remain the next checks.
