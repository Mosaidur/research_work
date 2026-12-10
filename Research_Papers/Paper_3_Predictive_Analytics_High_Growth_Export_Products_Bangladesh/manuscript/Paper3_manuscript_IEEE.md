# Predicting High-Growth Export Products from Product-Level Trade Data: Evidence from Bangladesh

Abstract: Export diversification is a stated policy aim in Bangladesh, but identifying which narrow product lines will grow fast is difficult. We build a leakage-checked panel of 8-digit (HS-8) export values for 5,347 product codes over fiscal years 2011-12 to 2025-26 and define a pre-specified target: a product with at least US$100,000 in exports whose value grows at 20% a year or more over the next two years and never falls below its starting level (prevalence 23.7% among 9,565 eligible product-years). We compare simple rules, classical time-series models, regularised logistic regressions, tree ensembles and further machine-learning methods in an expanding-window design with seven test years (2017 to 2023), and judge them with ranking metrics against a shuffled-label no-skill level. The best models reach a mean lift (PR-AUC divided by prevalence) of 1.16 and an AUC of about 0.55, against a no-skill lift of 1.03; the top 50 products flagged each year are about 31% to 33% high growth, against 23% by chance. Simple momentum rules and classical time-series models do not beat chance. Tree ensembles do not outperform regularised logistic regression, richer market-structure features help mainly random forests, and predicted probabilities are not calibrated. Stricter growth labels give higher discrimination (AUC up to 0.67 at 50% growth) but are noisier. We conclude that two-year-ahead high-growth prediction at HS-8 level is possible only to a modest degree with annual product data, and we report the results as a reproducible benchmark and a short list for further screening, not as a forecasting system.

Index Terms: export diversification, product-level forecasting, machine learning, gradient boosting, lift, Bangladesh, HS-8

I. INTRODUCTION

Bangladesh's exports are concentrated in a small number of garment product groups, and national policy documents call for diversification [1, 2, 3]. Governments and exporters need ways to spot product lines with growth potential early, before the growth is visible in aggregate statistics. The economic-complexity literature shows that the products a country already exports shape what it can export next [4, 5, 6], and recent machine-learning work predicts product progression and new export opportunities from trade data [7, 8, 9, 10]. Studies of Bangladesh mostly forecast total or garment exports with time-series or econometric models [11, 12]. We found no published study that predicts which narrow (8-digit) product lines of Bangladesh will become high-growth exports with a reproducible, time-ordered evaluation.

This paper asks a deliberately plain question: given the export history of an HS-8 product up to year t, can a model rank products by their chance of growing at 20% a year or more over the next two years better than chance, and better than simple rules? We pre-specified five hypotheses before the final runs: H1 models beat chance; H2 richer market-structure features beat a base feature set; H3 gradient-boosted trees beat regularised logistic regression; H4 stricter labels give higher lift; H5 a model beats the last-year-growth rule.

Contributions: (i) a documented HS-8 panel built from 15 fiscal years of Export Promotion Bureau (EPB) country-wise tables with leakage and label checks; (ii) a pre-specified, time-ordered benchmark of 27 model-and-feature-set combinations plus rules and time-series baselines with a permutation-based no-skill level, chapter-clustered bootstrap intervals and multiple-comparison correction; (iii) evidence on what drives the scores and on how label strictness changes the result; (iv) a transparent negative and small-effect finding that should calibrate expectations for product-level forecasting.

II. RELATED WORK

Hidalgo et al. [4] and Hausmann et al. [5] link a country's export basket to its development path, and Cadot et al. [6] describe how diversification changes with income. Albora et al. [7] and Fessina et al. [8] apply machine learning to product progression and to key products that trigger new exports, and Tacchella et al. [13], Che [9] and Gnecco et al. [10] study relatedness and recommendation of export products with learned models. Micocci and Rungi [14] predict exporters at the firm level. Work on export forecasting compares ARIMA and ETS for Bangladeshi garment exports [12], uses nonlinear autoregressive models with machine learning for total exports [11], and applies reconciliation to Swiss exports [15]. Gradient boosting [16, 17, 18] and random forests [19] are standard tools in data-rich forecasting [20, 21], and evaluation of time-ordered data needs care [22]. Our work differs from these in the target (a high-growth label at HS-8 level for one country), in the emphasis on honest baselines and a no-skill level, and in reporting small effects.

III. DATA

Source: the EPB country-wise export tables by HS product code, one release per fiscal year (July to June), US$ values. We parsed 15 full-year releases (FY2011-12 to FY2025-26; FY2010-11 is incomplete and FY2026-27 is partial) and kept the 8-digit tables. Fiscal years are indexed by their start year. The panel has 5,347 HS-8 codes. For each code and year we use the total value, the number of destination markets, the share of the largest market and, from the country-level rows, market-structure measures. Tables at 2, 4 and 8 digits agree in total value; the native 6-digit sheet is short by up to 3% and is not used. Parsed annual totals range from US$24.2 bn (FY2011-12) to US$52.1 bn (FY2021-22), and for FY2011-12 to FY2021-22 and FY2024-25 they match the headline figures reported in the press. FY2022-23 is parsed at US$46.4 bn, whereas the EPB first announced US$55.6 bn [23]; press reports state that the EPB later revised its FY2022-23 and FY2023-24 export figures downward by about US$20 bn after a discrepancy with central-bank data was found [24]. The tables used here therefore appear to contain revised values for the last years and unrevised values for earlier years, which creates a level break that we treat as a data limitation (Section VII).

Data limits. HS code editions changed during the period; 10% of rows are the first appearance of a code in an edition-change year, and excluding them changes the prevalence only from 0.241 to 0.237. About 48% of codes have gaps. In FY2017-18 888 codes (1.7% of value) are absent for one year, 69% of which return later; the cause is not confirmed (an HS 2017 effect is a conjecture). Filling these gaps does not change the results. Taka values and quantities are mostly empty, and adding a Taka exchange-rate series, region shares and a Taka-based label did not improve results.

IV. METHOD

A. Target and eligibility

For origin year t and horizon h = 2, a product is eligible if its value in t is at least US$100,000, it has at least three years of positive exports and its value in t-1 is positive. The label is 1 if the compound annual growth from t to t+2 is at least 20% and the value never falls below its year-t value in between. This gives 9,565 product-years over origins 2013 to 2023, with prevalence 0.237 (by origin from 0.153 to 0.367). We also evaluate growth thresholds of 20%, 30%, 40% and 50% and horizons of 1, 2 and 3 years.

B. Features

The base set has 30 features: size and rank, 1- and 2-year growth, 3-year CAGR, volatility and trend, whether the product was high growth in the previous window, number of markets and its change, largest-market share, age, years active, chapter growth, 12 chapter dummies, the economy-wide export growth of the year, and two missing-value flags. The rich set adds 22 features: market concentration and its change, new and lost markets and the share of value in new markets, growth in the largest markets, three-year-ago growth, acceleration, distance from the recent peak, five-year variation, share growth, growth and share among peer products in the same HS-6 and HS-4 groups, rank within the chapter, and past high-growth rates of the chapter and group. A pruned set removes age, years active and chapter growth (49 features); it was derived from an ablation on the same test years and is exploratory. A leakage test replaces all post-origin data by random numbers and confirms that the features are unchanged.

C. Models

Rules: last-year growth, three-year CAGR, previous-label persistence, size rank. Time series on the log value: naive drift (full history and last three years), damped-trend exponential smoothing and ARIMA(1,1,0) with drift, with the forecast growth as score. Regularised and standard learners: logistic regression, ridge and lasso logistic regression, decision tree, k-nearest neighbours, support-vector machine, multilayer perceptron. Ensembles: random forest, extra trees, gradient boosting, XGBoost, LightGBM and CatBoost [18, 25]. Extras: a rank average, a stacked logistic regression and a ridge logit with a penalised intercept per chapter. Tree models are averaged over five seeds.

D. Evaluation

Expanding window: for each test origin o from 2017 to 2023 (seven origins), models are trained on origins up to o-2 so that no label overlaps the test window, and hyperparameters are chosen on the latest earlier origin only. The main metric is lift = PR-AUC divided by the prevalence in the test origin, averaged over origins. We also report AUC, precision among the 50 highest-scored products, NDCG@50, Brier score, and accuracy-type measures at fixed cut-offs. The no-skill level is measured by shuffling labels within each test origin. Uncertainty comes from a bootstrap that resamples HS-2 chapters (2,000 replicates, the same draw for all models) and, as a check, from resampling the seven test origins. Hypothesis tests use Holm correction across all 27 model rows.

V. RESULTS

A. Overall performance (H1, H5)

Table 1 and Figure 2 give lift, AUC and top-50 precision for the base label. All 27 model-feature-set rows have a lift above the no-skill level of 1.026, and H1 is supported for each (Holm-adjusted p below 0.03). The best single results are ridge, lasso and CatBoost with a lift of about 1.16 (AUC 0.54 to 0.55). The four simple rules score 0.88 to 1.01, at or below chance; the best rule, last-year growth, has a lift of 1.008 (95% interval 0.96 to 1.10). Against that rule, CatBoost gains +0.153 (interval 0.05 to 0.28; Holm p 0.032), the only model for which H5 survives the correction; the random forest and the logistic and boosted models gain +0.13 to +0.15 with Holm p between 0.06 and 0.11. Resampling the test years instead of chapters gives +0.153 with interval 0.03 to 0.28 for CatBoost and a borderline interval for ridge. The effect over no-skill is about +0.12 to +0.15 in lift, and the lift is not above 1.0 in every year (ridge 0.98 in 2021; Figure 4).

Table 1. Lift, AUC and top-50 precision (multiple of the base rate), rich feature set, mean over seven test origins.

The best single configuration (CatBoost, pruned set) has a lift of 1.169 and AUC 0.554.

Classical time-series models do not beat chance (Table 2): damped ETS 1.042, drift over three years 1.003, ARIMA 0.985, full-history drift 0.965, with AUC 0.47 to 0.52. Extending a product's own trend does not identify the next high-growth products; the gains of the learners come from cross-product information.

Table 2. Time-series baselines and combinations (mean lift).

B. Feature richness and model class (H2, H3)

Adding the 22 market-structure and peer features raises lift by +0.000 to +0.049; only the random forest gains reliably (+0.048, interval 0.02 to 0.09, Holm p 0.007). H2 is therefore supported for random forests only. Gradient-boosted trees do not outperform ridge logistic regression (differences -0.021 to +0.002, Holm p about 1), so H3 is not supported. The pruned set is slightly better than the rich set (+0.006 to +0.019) but this was chosen on the same test years and is not significant. Ensembling gives a small gain (rank average 1.171 against 1.159 for the best single model); a learned stack is worse (1.136) because few earlier origins are available, and chapter intercepts add +0.008.

C. Stricter labels (H4)

Table 3 and Figure 3 show lift and AUC by growth threshold at the two-year horizon. Both rise with the threshold: for CatBoost lift goes from 1.13 (20%) to 1.64 (50%) and AUC from 0.543 to 0.665, while the last-year-growth rule stays at AUC 0.47 to 0.48. Because AUC does not depend on prevalence, the gain is not only a consequence of the rarer positive class. The no-skill lift also rises slowly (1.03 to 1.06), and strict labels have few positives (108 per origin at 50%) and a large spread across years (standard deviation of the ridge lift 0.27 at 50% growth over two years and 0.47 at 50% growth over three years). H4 is supported in direction, with the noise caveat.

Table 3. Two-year horizon, base features, mean over seven test origins.

Base-size robustness. Raising the minimum base value from US$30,000 to US$100,000, US$300,000 and US$1 million leaves model lift between 1.10 and 1.18 (AUC 0.52 to 0.56). The advantage over the last-year-growth rule shrinks with size: at US$1 million that rule reaches a lift of 1.15, so for larger products the models add little over simple momentum in this run.

D. Classification metrics and calibration

Accuracy is not informative: predicting that no product grows gives 0.766, while the models reach 0.67 to 0.75 when the top 50 or the top 20% of scores are called positive; balanced accuracy is 0.51 to 0.52. Among the top 50 about 32% to 34% are high growth (base rate 23.4%), but those 50 contain only about 7% of all high-growth products (recall 0.074); the top fifth has precision 0.26 to 0.28 and recall 0.22 to 0.24. Predicted probabilities are over-dispersed (the top fifth of CatBoost scores has a predicted rate of 0.38 and an observed rate of 0.28), the Brier score is worse than a constant forecast (skill -0.04 to -0.09) and Platt recalibration on the previous origin does not repair it. Scores are therefore useful for ranking, not as probabilities.

E. What the models use

SHAP values for LightGBM (Figure 5) are spread widely: market-structure features carry 30% of the total, growth history 23%, size 21%, peer features 12%, age 6.5%, the economy-wide export growth 4% and chapter dummies 3.5%. The largest single features are the product's size rank within its chapter, the share of value in newly entered markets, age, and the number of new markets; partial-dependence effects are a few percentage points on a base of about 0.21. The macro year is not the source of the edge (dropping it lowers lift by only 0.006 to 0.008). The explanation shows what the model uses, not causes.

F. Stability and a ranked list

A rank average of ridge, CatBoost and LightGBM had a top-50 precision of 1.31 times the base rate over the test years (0.91, 0.79, 1.69, 1.81, 1.25, 1.46, 1.29 for 2017 to 2023), so in two years it did no better than chance. The top-50 lists overlap little from one year to the next (Jaccard 0.22), and only 21 of the 50 highest-ranked products of FY2025-26 are in the top 50 in all ten seed runs. The FY2025-26 list (1,059 eligible products) is dominated by small garment and accessory lines (US$0.2 to 2.3 million) that fell sharply in the last year; the models appear to favour rebounds from a low base, which the label counts as growth. The list should be read as a short list for further analysis.

VI. DISCUSSION

The central finding is a small but statistically supported ranking skill that is almost independent of the model, together with rules and time-series models that do not beat chance. This fits a view in which growth of a narrow product line over two years is mostly idiosyncratic, with some predictable structure in size, market breadth and peer behaviour. The weak gain from complex models (trees do not beat ridge) matches the limited signal and the modest sample (9,565 rows from about 1,000 products a year). Stricter labels are easier to rank, which suggests that very fast growers have more distinctive profiles, but those labels carry more noise.

Implications. The results caution against presenting product-level forecasts as precise. A practical use is screening: reduce a long list of eligible products to a shorter list with a higher share of future high-growth products (about 31% to 33% against 23%), followed by expert review.

VII. LIMITATIONS

(1) Only the EPB annual product tables are used, with no price, tariff, firm or world-demand data; the Taka and region additions did not help. (2) Seven test years give wide year-to-year spread, and the chapter-clustered bootstrap understates it; the pruned feature set was derived on the same test years. (3) Hyperparameter grids were small and fixed; strict-label and robustness runs used base features and fast settings. (4) Part of the HS-8 history is affected by code changes and a one-year drop in codes in FY2017-18; the cause is not confirmed. (5) The export values for FY2022-23 and FY2023-24 appear to be post-revision figures while earlier years are not, so product values can shift between FY2021-22 and FY2022-23 for reasons unrelated to real growth; labels with end years in FY2022-23 or later (test origins 2020 to 2023) are exposed to this. The lift of CatBoost and ridge in these origins (about 1.19 and 1.17) is not lower than in the unaffected origins 2017 to 2019 (about 1.12 and 1.14), which is reassuring but not a formal test, and the revised series could not be verified product by product. (6) A model confidence set and a full mixed-effects model were not run. (7) Results were produced in interactive notebook sessions; a full regeneration run is part of the release checks.

VIII. CONCLUSION

Using 15 years of HS-8 export data for Bangladesh, regularised logistic regression and gradient-boosted trees rank products by two-year high-growth chance better than chance and better than simple rules, with a lift of about 1.16 against a no-skill level of 1.03, but the gain is small, does not depend on the model class, and is not present in every year. Probabilities are not calibrated and accuracy measures are uninformative. The practical value lies in screening and in setting realistic expectations. Future work should add price, tariff and demand data, firm-level information, longer histories, and prospective evaluation of published short lists.

DATA AND CODE AVAILABILITY

[To be completed: the parsing and modelling code is in the project repository; the EPB source tables and the derived HS-8 panel with documentation are described in the dataset notes; redistribution terms of the EPB data must be confirmed before release.]

REFERENCES

[1] M. A. Razzaque, M. R. I. Rabi, and B. K. Dey, "Fostering export diversification in Bangladesh: Issues and way forward," Asian Development Bank, Manila, Philippines, South Asia Working Paper WPS240339-2, 2024.
[2] E. Ginting, M. A. Razzaque, and R. Hasan, "Export diversification in Bangladesh: Overcoming policy impediments," Asian Econ. Policy Rev., vol. 20, no. 1, pp. 57-75, 2025.
[3] Delechat et al., "Economic diversification in developing countries: Lessons from country experiences with broad-based and industrial policies," Int. Monetary Fund, Washington, DC, USA, Departmental Paper DP/2024/006, 2024, doi: 10.5089/9798400240201.087.
[4] C. A. Hidalgo, B. Klinger, A.-L. Barabasi, and R. Hausmann, "The product space conditions the development of nations," Science, vol. 317, no. 5837, pp. 482-487, 2007.
[5] R. Hausmann, J. Hwang, and D. Rodrik, "What you export matters," J. Econ. Growth, vol. 12, no. 1, pp. 1-25, 2007.
[6] O. Cadot, C. Carrere, and V. Strauss-Kahn, "Export diversification: What's behind the hump?," Rev. Econ. Statist., vol. 93, no. 2, pp. 590-605, 2011.
[7] G. Albora, L. Pietronero, A. Tacchella, and A. Zaccaria, "Product progression: A machine learning approach to forecasting industrial upgrading," Sci. Rep., vol. 13, 2023, doi: 10.1038/s41598-023-28179-x.
[8] M. Fessina, G. Albora, A. Tacchella, and A. Zaccaria, "Identifying key products to trigger new exports: An explainable machine learning approach," J. Phys. Complex., vol. 5, no. 2, Art. no. 025003, 2024.
[9] N. X. Che, "Intelligent export diversification: An export recommendation system with machine learning," Int. Monetary Fund, Washington, DC, USA, Work. Paper WP/20/175, 2020.
[10] G. Gnecco, F. Nutarelli, and M. Riccaboni, "A machine learning approach to economic complexity based on matrix completion," Sci. Rep., vol. 12, 2022.
[11] T. Akhter et al., "Forecasting and unveiling the impeded factors of total export of Bangladesh using nonlinear autoregressive distributed lag and machine learning algorithms," Heliyon, vol. 10, no. 17, Art. no. e36274, 2024.
[12] M. P. Ali, A. Z. Sadia, and M. Khanam, "ARIMA vs. ETS for RMG export forecasting of Bangladesh: A comparative study on model accuracy," Dhaka Univ. J. Sci., vol. 73, no. 2, pp. 101-105, 2025.
[13] A. Tacchella, A. Zaccaria, M. Miccheli, and L. Pietronero, "Relatedness in the era of machine learning," 2021, arXiv:2103.06017.
[14] F. Micocci and A. Rungi, "Predicting exporters with machine learning," World Trade Rev., vol. 22, no. 5, pp. 584-607, 2023, doi: 10.1017/S1474745623000265.
[15] F. Eckert, R. J. Hyndman, and A. Panagiotelis, "Forecasting Swiss exports using Bayesian forecast reconciliation," Eur. J. Oper. Res., vol. 291, no. 2, pp. 693-710, 2021, doi: 10.1016/j.ejor.2020.09.046.
[16] J. H. Friedman, "Greedy function approximation: A gradient boosting machine," Ann. Statist., vol. 29, no. 5, pp. 1189-1232, 2001.
[17] T. Chen and C. Guestrin, "XGBoost: A scalable tree boosting system," in Proc. 22nd ACM SIGKDD Int. Conf. Knowl. Discovery Data Mining, 2016, pp. 785-794, doi: 10.1145/2939672.2939785.
[18] G. Ke et al., "LightGBM: A highly efficient gradient boosting decision tree," in Proc. Adv. Neural Inf. Process. Syst. (NIPS), 2017.
[19] L. Breiman, "Random forests," Mach. Learn., vol. 45, no. 1, pp. 5-32, 2001.
[20] M. C. Medeiros et al., "Forecasting inflation in a data-rich environment: The benefits of machine learning methods," J. Bus. Econ. Statist., vol. 39, no. 1, pp. 98-119, 2021.
[21] S. Mullainathan and J. Spiess, "Machine learning: An applied econometric approach," J. Econ. Perspect., vol. 31, no. 2, pp. 87-106, 2017.
[22] C. Bergmeir and J. M. Benitez, "On the use of cross-validation for time series predictor evaluation," Inf. Sci., vol. 191, pp. 192-213, 2012.
[23] "Exports bring home record $55.56b in FY23," The Daily Star, Dhaka, Bangladesh. [Online]. Available: https://www.thedailystar.net/news/bangladesh/news/exports-bring-home-record-5556b-fy23-3360246 (accessed Dec. 10, 2026).
[24] "Initial revision finds $20b lesser earnings in two fiscals," The Financial Express, Dhaka, Bangladesh. [Online]. Available: https://thefinancialexpress.com.bd/trade/initial-revision-finds-20b-lesser-earnings-in-two-fiscalsv (accessed Dec. 10, 2026).
[25] L. Prokhorenkova et al., "CatBoost: Unbiased boosting with categorical features," in Proc. Adv. Neural Inf. Process. Syst. (NeurIPS), 2018.
