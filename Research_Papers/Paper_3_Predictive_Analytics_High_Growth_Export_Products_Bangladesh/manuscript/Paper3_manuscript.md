# Predicting High-Growth Export Products from Product-Level Trade Data: Evidence from Bangladesh

[Author names and affiliations to be added]

## Abstract

Export diversification is a stated policy aim in Bangladesh, but identifying which narrow product lines will grow fast is difficult. We build a leakage-checked panel of 8-digit (HS-8) export values for 5,347 product codes over fiscal years 2011-12 to 2025-26 and define a pre-specified target: a product with at least US$100,000 in exports whose value grows at 20% a year or more over the next two years and never falls below its starting level (prevalence 23.7% among 9,565 eligible product-years). We compare simple rules, classical time-series models, regularised logistic regressions, tree ensembles and further machine-learning methods in an expanding-window design with seven test years (2017 to 2023), and judge them with ranking metrics against a shuffled-label no-skill level. The best models reach a mean lift (PR-AUC divided by prevalence) of 1.16 and an AUC of about 0.55, against a no-skill lift of 1.03; the top 50 products flagged each year are about 31% to 33% high growth, against 23% by chance. Simple momentum rules and classical time-series models do not beat chance. Tree ensembles do not outperform regularised logistic regression, richer market-structure features help mainly random forests, and predicted probabilities are not calibrated. Stricter growth labels give higher discrimination (AUC up to 0.67 at 50% growth) but are noisier. We conclude that two-year-ahead high-growth prediction at HS-8 level is possible only to a modest degree with annual product data, and we report the results as a reproducible benchmark and a short list for further screening, not as a forecasting system.

Keywords: export diversification, product-level forecasting, machine learning, gradient boosting, lift, Bangladesh, HS-8.

## 1. Introduction

Bangladesh's exports are concentrated in a small number of garment product groups, and national policy documents call for diversification [27, 28, 29]. Governments and exporters need ways to spot product lines with growth potential early, before the growth is visible in aggregate statistics. The economic-complexity literature shows that the products a country already exports shape what it can export next [1, 2, 3], and recent machine-learning work predicts product progression and new export opportunities from trade data [4, 5, 7, 8]. Studies of Bangladesh mostly forecast total or garment exports with time-series or econometric models [11, 12]. We found no published study that predicts which narrow (8-digit) product lines of Bangladesh will become high-growth exports with a reproducible, time-ordered evaluation.

This paper asks a deliberately plain question: given the export history of an HS-8 product up to year t, can a model rank products by their chance of growing at 20% a year or more over the next two years better than chance, and better than simple rules? We pre-specified five hypotheses before the final runs: H1 models beat chance; H2 richer market-structure features beat a base feature set; H3 gradient-boosted trees beat regularised logistic regression; H4 stricter labels give higher lift; H5 a model beats the last-year-growth rule.

Contributions: (i) a documented HS-8 panel built from 15 fiscal years of Export Promotion Bureau (EPB) country-wise tables with leakage and label checks; (ii) a pre-specified, time-ordered benchmark of 27 model-and-feature-set combinations plus rules and time-series baselines with a permutation-based no-skill level, chapter-clustered bootstrap intervals and multiple-comparison correction; (iii) evidence on what drives the scores and on how label strictness changes the result; (iv) a transparent negative and small-effect finding that should calibrate expectations for product-level forecasting.

## 2. Related work

Hidalgo et al. [1] and Hausmann et al. [2] link a country's export basket to its development path, and Cadot et al. [3] describe how diversification changes with income. Albora et al. [4] and Fessina et al. [5] apply machine learning to product progression and to key products that trigger new exports, and Tacchella et al. [6], Che [7] and Gnecco et al. [8] study relatedness and recommendation of export products with learned models. Micocci and Rungi [9] predict exporters at the firm level. Work on export forecasting compares ARIMA and ETS for Bangladeshi garment exports [12], uses nonlinear autoregressive models with machine learning for total exports [11], and applies reconciliation to Swiss exports [13]. Gradient boosting [17, 18, 19] and random forests [16] are standard tools in data-rich forecasting [20, 21], and evaluation of time-ordered data needs care [23]. Our work differs from these in the target (a high-growth label at HS-8 level for one country), in the emphasis on honest baselines and a no-skill level, and in reporting small effects.

## 3. Data

Source: the EPB country-wise export tables by HS product code, one release per fiscal year (July to June), US$ values. We parsed 15 full-year releases (FY2011-12 to FY2025-26; FY2010-11 is incomplete and FY2026-27 is partial) and kept the 8-digit tables. Fiscal years are indexed by their start year. The panel has 5,347 HS-8 codes. For each code and year we use the total value, the number of destination markets, the share of the largest market and, from the country-level rows, market-structure measures. Tables at 2, 4 and 8 digits agree in total value; the native 6-digit sheet is short by up to 3% and is not used. Parsed annual totals range from US$24.2 bn (FY2011-12) to US$52.1 bn (FY2021-22), and for FY2011-12 to FY2021-22 and FY2024-25 they match the headline figures reported in the press. FY2022-23 is parsed at US$46.4 bn, whereas the EPB first announced US$55.6 bn [32]; press reports state that the EPB later revised its FY2022-23 and FY2023-24 export figures downward by about US$20 bn after a discrepancy with central-bank data was found [33]. The tables used here therefore appear to contain revised values for the last years and unrevised values for earlier years, which creates a level break that we treat as a data limitation (Section VII).

Data limits. HS code editions changed during the period; 10% of rows are the first appearance of a code in an edition-change year, and excluding them changes the prevalence only from 0.241 to 0.237. About 48% of codes have gaps. In FY2017-18 888 codes (1.7% of value) are absent for one year, 69% of which return later; the cause is not confirmed (an HS 2017 effect is a conjecture). Filling these gaps does not change the results. Taka values and quantities are mostly empty, and adding a Taka exchange-rate series, region shares and a Taka-based label did not improve results.

## 4. Method

### 4.1 Target and eligibility

For origin year t and horizon h = 2, a product is eligible if its value in t is at least US$100,000, it has at least three years of positive exports and its value in t-1 is positive. The label is 1 if the compound annual growth from t to t+2 is at least 20% and the value never falls below its year-t value in between. This gives 9,565 product-years over origins 2013 to 2023, with prevalence 0.237 (by origin from 0.153 to 0.367). We also evaluate growth thresholds of 20%, 30%, 40% and 50% and horizons of 1, 2 and 3 years.

### 4.2 Features

The base set has 30 features: size and rank, 1- and 2-year growth, 3-year CAGR, volatility and trend, whether the product was high growth in the previous window, number of markets and its change, largest-market share, age, years active, chapter growth, 12 chapter dummies, the economy-wide export growth of the year, and two missing-value flags. The rich set adds 22 features: market concentration and its change, new and lost markets and the share of value in new markets, growth in the largest markets, three-year-ago growth, acceleration, distance from the recent peak, five-year variation, share growth, growth and share among peer products in the same HS-6 and HS-4 groups, rank within the chapter, and past high-growth rates of the chapter and group. A pruned set removes age, years active and chapter growth (49 features); it was derived from an ablation on the same test years and is exploratory. A leakage test replaces all post-origin data by random numbers and confirms that the features are unchanged.

### 4.3 Models

Rules: last-year growth, three-year CAGR, previous-label persistence, size rank. Time series on the log value: naive drift (full history and last three years), damped-trend exponential smoothing and ARIMA(1,1,0) with drift, with the forecast growth as score. Regularised and standard learners: logistic regression, ridge and lasso logistic regression, decision tree, k-nearest neighbours, support-vector machine, multilayer perceptron. Ensembles: random forest, extra trees, gradient boosting, XGBoost, LightGBM and CatBoost [19, 31]. Extras: a rank average, a stacked logistic regression and a ridge logit with a penalised intercept per chapter. Tree models are averaged over five seeds.

### 4.4 Evaluation

Expanding window: for each test origin o from 2017 to 2023 (seven origins), models are trained on origins up to o-2 so that no label overlaps the test window, and hyperparameters are chosen on the latest earlier origin only. The main metric is lift = PR-AUC divided by the prevalence in the test origin, averaged over origins. We also report AUC, precision among the 50 highest-scored products, NDCG@50, Brier score, and accuracy-type measures at fixed cut-offs. The no-skill level is measured by shuffling labels within each test origin. Uncertainty comes from a bootstrap that resamples HS-2 chapters (2,000 replicates, the same draw for all models) and, as a check, from resampling the seven test origins. Hypothesis tests use Holm correction across all 27 model rows.

## 5. Results

### 5.1 Overall performance (H1, H5)

Table 1 and Figure 2 give lift, AUC and top-50 precision for the base label. All 27 model-feature-set rows have a lift above the no-skill level of 1.026, and H1 is supported for each (Holm-adjusted p below 0.03). The best single results are ridge, lasso and CatBoost with a lift of about 1.16 (AUC 0.54 to 0.55). The four simple rules score 0.88 to 1.01, at or below chance; the best rule, last-year growth, has a lift of 1.008 (95% interval 0.96 to 1.10). Against that rule, CatBoost gains +0.153 (interval 0.05 to 0.28; Holm p 0.032), the only model for which H5 survives the correction; the random forest and the logistic and boosted models gain +0.13 to +0.15 with Holm p between 0.06 and 0.11. Resampling the test years instead of chapters gives +0.153 with interval 0.03 to 0.28 for CatBoost and a borderline interval for ridge. The effect over no-skill is about +0.12 to +0.15 in lift, and the lift is not above 1.0 in every year (ridge 0.98 in 2021).

Table 1. Lift, AUC and top-50 precision (multiple of the base rate), rich feature set, mean over seven test origins.

| Model | Lift | AUC | Top-50 precision |
|---|---|---|---|
| Ridge logit | 1.159 | 0.544 | 1.32 |
| Lasso logit | 1.158 | 0.548 | 1.32 |
| CatBoost | 1.155 | 0.545 | 1.30 |
| Logit (all features) | 1.149 | 0.542 | 1.32 |
| LightGBM | 1.144 | 0.537 | 1.27 |
| XGBoost | 1.142 | 0.540 | 1.31 |
| Random forest | 1.138 | 0.547 | 1.27 |
| Gradient boosting | 1.132 | 0.541 | 1.23 |
| MLP | 1.100 | 0.532 | 1.11 |
| Extra trees | 1.098 | 0.526 | 1.15 |
| Decision tree | 1.044 | 0.503 | 1.29 |
| SVM | 1.043 | 0.509 | 0.98 |
| k-NN | 1.031 | 0.502 | 1.02 |
| Rule: last-year growth | 1.008 | 0.480 | 0.94 |
| Rule: 3-year growth | 0.985 | 0.477 | 0.87 |
| Rule: previous label | 0.975 | 0.460 | 1.05 |
| Rule: size rank | 0.884 | 0.447 | 0.45 |

The best single configuration (CatBoost, pruned set) has a lift of 1.169 and AUC 0.554.

Classical time-series models do not beat chance (Table 2): damped ETS 1.042, drift over three years 1.003, ARIMA 0.985, full-history drift 0.965, with AUC 0.47 to 0.52. Extending a product's own trend does not identify the next high-growth products; the gains of the learners come from cross-product information.

Table 2. Time-series baselines and combinations (mean lift).

| Method | Lift |
|---|---|
| Damped ETS | 1.042 |
| Drift, last 3 years | 1.003 |
| ARIMA(1,1,0) with drift | 0.985 |
| Drift, whole history | 0.965 |
| Rank average of five models | 1.171 |
| Stack (learned weights, 2019-2023) | 1.136 |
| Ridge with chapter intercepts | 1.168 |

### 5.2 Feature richness and model class (H2, H3)

Adding the 22 market-structure and peer features raises lift by +0.000 to +0.049; only the random forest gains reliably (+0.048, interval 0.02 to 0.09, Holm p 0.007). H2 is therefore supported for random forests only. Gradient-boosted trees do not outperform ridge logistic regression (differences -0.021 to +0.002, Holm p about 1), so H3 is not supported. The pruned set is slightly better than the rich set (+0.006 to +0.019) but this was chosen on the same test years and is not significant. Ensembling gives a small gain (rank average 1.171 against 1.159 for the best single model); a learned stack is worse (1.136) because few earlier origins are available, and chapter intercepts add +0.008.

### 5.3 Stricter labels (H4)

Table 3 and Figure 3 show lift and AUC by growth threshold at the two-year horizon. Both rise with the threshold: for CatBoost lift goes from 1.13 (20%) to 1.64 (50%) and AUC from 0.543 to 0.665, while the last-year-growth rule stays at AUC 0.47 to 0.48. Because AUC does not depend on prevalence, the gain is not only a consequence of the rarer positive class. The no-skill lift also rises slowly (1.03 to 1.06), and strict labels have few positives (108 per origin at 50%) and a large spread across years (standard deviation of the ridge lift 0.27 at 50% growth over two years and 0.47 at 50% growth over three years). H4 is supported in direction, with the noise caveat.

Table 3. Two-year horizon, base features, mean over seven test origins.

| Growth threshold | Prevalence | No-skill lift | Ridge lift | CatBoost lift | Ridge AUC | CatBoost AUC | Rule lift |
|---|---|---|---|---|---|---|---|
| 20% | 0.234 | 1.030 | 1.135 | 1.133 | 0.537 | 0.543 | 1.008 |
| 30% | 0.185 | 1.034 | 1.227 | 1.240 | 0.569 | 0.579 | 1.032 |
| 40% | 0.149 | 1.044 | 1.406 | 1.421 | 0.605 | 0.624 | 1.059 |
| 50% | 0.120 | 1.060 | 1.625 | 1.639 | 0.644 | 0.665 | 1.079 |

Base-size robustness. Raising the minimum base value from US$30,000 to US$100,000, US$300,000 and US$1 million leaves model lift between 1.10 and 1.18 (AUC 0.52 to 0.56). The advantage over the last-year-growth rule shrinks with size: at US$1 million that rule reaches a lift of 1.15, so for larger products the models add little over simple momentum in this run.

### 5.4 Classification metrics and calibration

Accuracy is not informative: predicting that no product grows gives 0.766, while the models reach 0.67 to 0.75 when the top 50 or the top 20% of scores are called positive; balanced accuracy is 0.51 to 0.52. Among the top 50 about 32% to 34% are high growth (base rate 23.4%), but those 50 contain only about 7% of all high-growth products (recall 0.074); the top fifth has precision 0.26 to 0.28 and recall 0.22 to 0.24. Predicted probabilities are over-dispersed (the top fifth of CatBoost scores has a predicted rate of 0.38 and an observed rate of 0.28), the Brier score is worse than a constant forecast (skill -0.04 to -0.09) and Platt recalibration on the previous origin does not repair it. Scores are therefore useful for ranking, not as probabilities.

### 5.5 What the models use

SHAP values for LightGBM (Figure 5) are spread widely: market-structure features carry 30% of the total, growth history 23%, size 21%, peer features 12%, age 6.5%, the economy-wide export growth 4% and chapter dummies 3.5%. The largest single features are the product's size rank within its chapter, the share of value in newly entered markets, age, and the number of new markets; partial-dependence effects are a few percentage points on a base of about 0.21. The macro year is not the source of the edge (dropping it lowers lift by only 0.006 to 0.008). The explanation shows what the model uses, not causes.

### 5.6 Stability and a ranked list

A rank average of ridge, CatBoost and LightGBM had a top-50 precision of 1.31 times the base rate over the test years (0.91, 0.79, 1.69, 1.81, 1.25, 1.46, 1.29 for 2017 to 2023), so in two years it did no better than chance. The top-50 lists overlap little from one year to the next (Jaccard 0.22), and only 21 of the 50 highest-ranked products of FY2025-26 are in the top 50 in all ten seed runs. The FY2025-26 list (1,059 eligible products) is dominated by small garment and accessory lines (US$0.2 to 2.3 million) that fell sharply in the last year; the models appear to favour rebounds from a low base, which the label counts as growth. The list should be read as a short list for further analysis.

## 6. Discussion

The central finding is a small but statistically supported ranking skill that is almost independent of the model, together with rules and time-series models that do not beat chance. This fits a view in which growth of a narrow product line over two years is mostly idiosyncratic, with some predictable structure in size, market breadth and peer behaviour. The weak gain from complex models (trees do not beat ridge) matches the limited signal and the modest sample (9,565 rows from about 1,000 products a year). Stricter labels are easier to rank, which suggests that very fast growers have more distinctive profiles, but those labels carry more noise.

Implications. The results caution against presenting product-level forecasts as precise. A practical use is screening: reduce a long list of eligible products to a shorter list with a higher share of future high-growth products (about 31% to 33% against 23%), followed by expert review.

## 7. Limitations

(1) Only the EPB annual product tables are used, with no price, tariff, firm or world-demand data; the Taka and region additions did not help. (2) Seven test years give wide year-to-year spread, and the chapter-clustered bootstrap understates it; the pruned feature set was derived on the same test years. (3) Hyperparameter grids were small and fixed; strict-label and robustness runs used base features and fast settings. (4) Part of the HS-8 history is affected by code changes and a one-year drop in codes in FY2017-18; the cause is not confirmed. (5) The export values for FY2022-23 and FY2023-24 appear to be post-revision figures while earlier years are not, so product values can shift between FY2021-22 and FY2022-23 for reasons unrelated to real growth; labels with end years in FY2022-23 or later (test origins 2020 to 2023) are exposed to this. The lift of CatBoost and ridge in these origins (about 1.19 and 1.17) is not lower than in the unaffected origins 2017 to 2019 (about 1.12 and 1.14), which is reassuring but not a formal test, and the revised series could not be verified product by product. (6) A model confidence set and a full mixed-effects model were not run. (7) Results were produced in interactive notebook sessions; a full regeneration run is part of the release checks.

## 8. Conclusion

Using 15 years of HS-8 export data for Bangladesh, regularised logistic regression and gradient-boosted trees rank products by two-year high-growth chance better than chance and better than simple rules, with a lift of about 1.16 against a no-skill level of 1.03, but the gain is small, does not depend on the model class, and is not present in every year. Probabilities are not calibrated and accuracy measures are uninformative. The practical value lies in screening and in setting realistic expectations. Future work should add price, tariff and demand data, firm-level information, longer histories, and prospective evaluation of published short lists.

## Data and code availability

[To be completed: the parsing and modelling code is in the project repository; the EPB source tables and the derived HS-8 panel with documentation are described in the dataset notes; redistribution terms of the EPB data must be confirmed before release.]

## References

[1] Hidalgo, C. A., Klinger, B., Barabasi, A.-L., Hausmann, R. (2007). The Product Space Conditions the Development of Nations. Science 317(5837):482-487.
[2] Hausmann, R., Hwang, J., Rodrik, D. (2007). What You Export Matters. Journal of Economic Growth 12(1):1-25.
[3] Cadot, O., Carrere, C., Strauss-Kahn, V. (2011). Export Diversification: What's behind the Hump? Review of Economics and Statistics 93(2):590-605.
[4] Albora, G., Pietronero, L., Tacchella, A., Zaccaria, A. (2023). Product progression: a machine learning approach to forecasting industrial upgrading. Scientific Reports.
[5] Fessina, M., Albora, G., Tacchella, A., Zaccaria, A. (2024). Identifying key products to trigger new exports: an explainable machine learning approach. Journal of Physics: Complexity 5(2):025003.
[6] Tacchella, A., Zaccaria, A., Miccheli, M., Pietronero, L. (2021). Relatedness in the Era of Machine Learning. arXiv:2103.06017.
[7] Che, N. X. (2020). Intelligent Export Diversification: An Export Recommendation System with Machine Learning. IMF Working Paper WP/20/175.
[8] Gnecco, G., Nutarelli, F., Riccaboni, M. (2022). A machine learning approach to economic complexity based on matrix completion. Scientific Reports 12.
[9] Micocci, F., Rungi, A. (2023). Predicting exporters with machine learning. World Trade Review 22(5):584-607.
[11] Akhter, T. et al. (2024). Forecasting and unveiling the impeded factors of total export of Bangladesh using nonlinear autoregressive distributed lag and machine learning algorithms. Heliyon 10(17):e36274.
[12] Ali, M. P., Sadia, A. Z., Khanam, M. (2025). ARIMA vs. ETS for RMG Export Forecasting of Bangladesh. Dhaka University Journal of Science 73(2):101-105.
[13] Eckert, F., Hyndman, R. J., Panagiotelis, A. (2021). Forecasting Swiss exports using Bayesian forecast reconciliation. European Journal of Operational Research 291(2):693-710.
[16] Breiman, L. (2001). Random Forests. Machine Learning 45(1):5-32.
[17] Friedman, J. H. (2001). Greedy Function Approximation: A Gradient Boosting Machine. Annals of Statistics 29(5):1189-1232.
[18] Chen, T., Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. KDD '16.
[19] Ke, G. et al. (2017). LightGBM: A Highly Efficient Gradient Boosting Decision Tree. NIPS 2017.
[20] Medeiros, M. C. et al. (2021). Forecasting Inflation in a Data-Rich Environment. Journal of Business and Economic Statistics 39(1):98-119.
[21] Mullainathan, S., Spiess, J. (2017). Machine Learning: An Applied Econometric Approach. Journal of Economic Perspectives 31(2):87-106.
[23] Bergmeir, C., Benitez, J. M. (2012). On the use of cross-validation for time series predictor evaluation. Information Sciences 191:192-213.
[27] Razzaque, M. A., Rabi, M. R. I., Dey, B. K. (2024). Fostering Export Diversification in Bangladesh: Issues and Way Forward. ADB South Asia Working Paper WPS240339-2.
[28] Ginting, E., Razzaque, M. A., Hasan, R. (2025). Export Diversification in Bangladesh: Overcoming Policy Impediments. Asian Economic Policy Review 20(1):57-75.
[29] IMF staff (2024). Economic Diversification in Developing Countries. IMF Departmental Paper DP/2024/006.
[31] Prokhorenkova, L. et al. (2018). CatBoost: unbiased boosting with categorical features. NeurIPS 2018. [to be verified]

Note: numbers in brackets follow the list in the project's reference file; reference numbers 10, 14, 15, 22, 24-26 and 30 are not cited in this draft.
