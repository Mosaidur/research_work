# Research Breakdown: Predicting High-Growth Export Products from Product-Level Trade Data (Bangladesh, HS-8)

Detailed account of every step, how each model works, why these models and not others, why the accuracy is modest, and how it can be improved.

## About this document

This report explains, in plain language and in enough technical detail to repeat the work, what was done in Paper 3 of the research series. It is written for the researcher who must defend the study, for a supervisor who wants the reasoning behind each choice, and for a reader who wants to extend the work. Every number comes from a result file in the project (`outputs/final_*.md`, `outputs/stage*_results.md`) and from the activity log (`ACTIVITY_LOG.md`). Where a number was read from a screen and is approximate, or where a result has not been verified, this is stated.

The short version of the whole study is this. We built a clean table of how much each 8-digit product code was exported by Bangladesh in each of 15 fiscal years. We asked whether a model, looking only at what is known up to year t, can rank products by their chance of growing at 20% a year or more over the next two years. The answer is a careful "a little, but only a little." The best models are about 13 percentage points better than a coin-flip-quality ranking in terms of lift (1.16 against 1.03), and about 55% in AUC (50% is chance). Simple rules and classical forecasting models are no better than chance. The gain is real, small, and almost the same for very different models, which tells us the limit comes from the data and the problem, not from the choice of algorithm.

# 1. The problem and why it matters

## 1.1 Policy background

Bangladesh earns most of its export income from a small number of garment product groups. Policy papers on export diversification therefore ask which other product lines could become important. A government agency or an exporter would like an early warning: which narrow product lines, today small, are likely to grow fast over the next two years? A good early-warning list would focus attention, support and trade-promotion effort where it may pay off.

The difficulty is that a product line can grow fast for many reasons that are not in the export statistics: a new buyer, a tariff change in the destination, a currency move, a new factory. The question of the paper is therefore deliberately modest. It does not claim to forecast the exact growth of each product. It asks only whether the information available in annual product-level export records allows a ranking that is better than chance.

## 1.2 The research question and the five hypotheses

Given the export history of an HS-8 product up to year t, can a model rank products by their chance of high growth over the next two years better than chance and better than simple rules? Before the final runs we fixed five hypotheses so that the results could not be chosen after the fact:

| Hypothesis | Statement | Outcome |
|---|---|---|
| H1 | Models beat chance | Supported for all 27 model-and-feature-set rows (Holm-adjusted p below 0.03) |
| H2 | The richer feature set beats the base feature set | Supported for random forest only (+0.048 lift, Holm p 0.007); other models +0.000 to +0.040, not significant |
| H3 | Gradient-boosted trees beat regularised logistic regression | Not supported (differences -0.021 to +0.002) |
| H4 | Stricter labels (higher growth threshold, longer horizon) give higher lift | Supported in direction (lift and AUC rise), noisier |
| H5 | A model beats the last-year-growth rule | Supported for CatBoost after correction (+0.153, Holm p 0.032); suggestive for others (Holm 0.06 to 0.11) |

## 1.3 The scope decision: HS-8 only

The original plan used product codes at 2, 4, 6 and 8 digits and a method that keeps forecasts consistent across levels of the hierarchy. During the data work we found that the 2-, 4- and 8-digit tables agree in total value, but the native 6-digit sheet is short by 0.04% (FY2017-18) up to 3% (FY2023-24 to FY2025-26). We decided to use the 8-digit data only. This keeps the most detailed product unit, avoids a known inconsistency, and removes the need for the hierarchical method. The consequence is that one model family from the original plan, hierarchical reconciliation, was dropped (section 6.9).

# 2. How the work was carried out, step by step

The work followed a fixed order. Each step produced a file, and each file is listed in the activity log. The diagram shows the flow; the sections after it describe what happened at each step and why.

![Figure 1. Pipeline from raw files to outputs.](../figures/rep_pipeline.png)

## 2.1 Step A: preparation and planning

The research folder was reviewed and a plan was written before any data processing. The plan fixed the research question, the label, the model families, the ethics and journal rules, and a compliance gate. A library of 24 working notes ("skills") was written to guide each phase (research design, literature search, statistics and forecast evaluation, reproducibility, ethics, IEEE rules, novelty, Kaggle workflow). A list of 30 key references was selected from a literature review of 40 papers. The raw EPB files were copied into one working folder (229 spreadsheets, 421 MB).

## 2.2 Step B0: computing environment

Python 3.11 was installed. A local environment with pandas, scikit-learn, XGBoost, LightGBM, CatBoost, SHAP and statsmodels was created. Two problems appeared. The Kaggle command-line tool was blocked by the Windows application-control policy, and pandas could not load one of its libraries in the local environment. Instead of working around the policy, the compute route was moved to Kaggle notebooks in the browser, which already offered a signed-in account, free CPU time and a safe environment. A private Kaggle dataset holding the 229 raw files was created. This explains why every model number in the paper comes from a Kaggle notebook session (section 11 explains what this means for reproducibility).

## 2.3 Step B1 and B2: inventory and layout profiling

The first notebooks listed all 229 files, computed a SHA-256 checksum for each, and built a coverage table of fiscal year by month. The result: a full July-June release exists for 15 fiscal years from FY2011-12 to FY2025-26. FY2010-11 stops at March, and FY2026-27 is only partly released (to October). The FY2022-23 files were not in the original set; they were supplied from the researcher's own copy and uploaded as a second version of the dataset. In that set the September workbook carries a "July-August" period label, which is a labelling slip in the source.

Profiling then showed two layouts. The older files (FY2011-12 to FY2014-15 and FY2016-17, .xls) have digit sheets named "2 Digit", "4 Digit", "6 Digit", "8 Digit" with the label in column A and US$ in column B. FY2015-16 has one sheet per part with volume, thousand Taka and US$ columns. The newer files (FY2017-18 onward, .xlsx) have "Country Details", "Country Summary" and digit sheets with country in column A, HS code in column B and US$ in column C. FY2018-19 has two files, one of which is only a country summary and was skipped.

## 2.4 Step B3: parsing, reconciling and checking totals

A single parser handles both layouts. Country rows look like "XX: NAME" and product rows like "CODE: description". The result for the 8-digit level is 28,775 country-product rows across all years, with 5,268 distinct codes in the first parse (5,347 in the final panel after adding FY2022-23). The parser sums over countries to give, for each product and year, the total value, the number of destination markets and the share of the largest market.

Three checks were run. First, the totals at 2, 4 and 8 digits agree to four decimals in US$ billion for all 14 years that existed at that time. Second, the native 6-digit sheet falls short (section 1.3). Third, the yearly totals were compared with headline figures: FY2011-12 24.23, FY2012-13 26.93, FY2013-14 30.06, FY2014-15 31.08, FY2015-16 34.11, FY2016-17 34.66, FY2017-18 36.67, FY2018-19 40.54, FY2019-20 33.67, FY2020-21 38.76, FY2021-22 52.08, FY2022-23 46.43, FY2023-24 44.47, FY2024-25 48.28 and FY2025-26 48.00 (US$ billion).

![Figure 2. Total exports by fiscal year (US$ billion) as parsed.](../figures/fig1_exports_by_year.png)

## 2.5 The FY2022-23 finding

The FY2022-23 total (US$46.43 billion) is much lower than the US$55.55 billion that the EPB first announced for that year. A web search showed that press reports describe a mismatch between EPB and Bangladesh Bank figures and a downward revision of the FY2022-23 and FY2023-24 earnings by about US$20 billion in total. The parsed FY2022-23 (46.43) and FY2023-24 (44.47) totals are consistent with such a revision (about US$9 billion and US$11 billion below the first announcements), while earlier years and FY2024-25 match the first-reported figures. Therefore the files probably mix revised values (last years) with unrevised values (earlier years). This creates a level break between FY2021-22 and FY2022-23 that is not real growth.

We checked whether this harms the results. Labels with an end year of FY2022-23 or later belong to the test origins 2020 to 2023. The mean lift of CatBoost and ridge in those origins (1.19 and 1.17) is not lower than in the unaffected origins 2017 to 2019 (1.12 and 1.14). This is reassuring but it is not a formal test, and the revised series could not be verified product by product. The paper states it as a limitation, and the researcher should obtain the official EPB statement of the revision.

## 2.6 Step B3.6: product-code continuity and the HS edition problem

The Harmonized System is revised every five years, and an 8-digit national code can be split, merged or renamed. If many codes appeared only because of an edition change, a product that "grew from zero" might be an artefact. We therefore checked code continuity.

- Rows that are the first appearance of a code in an edition-change year make up about 10% of all rows. The high-growth rate among them is 0.200 against 0.241 for the rest; the overall prevalence changes only from 0.241 to 0.237 if they are removed. Edition changes do not drive the label.
- The value carried by code births and deaths is 0.01% to 0.2% of exports per year, except in 2012 (3.3%).
- About 48% of codes have gaps (years with no export between years with exports).
- At FY2017-18, which is also where the file layout changes, 888 codes (US$593 million, 1.7% of that year's value) are absent for one year, and 69% of them return later. Of these, 180 are at or above US$100,000. There is no value cut-off in the files, and the codes are mostly in chapters 84, 85 and 90. The cause is not confirmed (an HS 2017 restructuring is only an inference). Because such a gap makes a product look like it fell and then jumped, it affects labels at origins 2015, 2016 and 2018. A sensitivity run that filled the gap changed nothing.

No full HS concordance was built. A region code "BL" (2.5% of exports) could not be identified.

## 2.7 Step B4 and B5: panel table, label and leakage tests

For every product and year the panel has value, number of markets, largest-market share, and (from the country-level rows) the full market structure. A product is eligible at origin year t only if its value in t is at least US$100,000, it has at least three years of positive exports, and its value in the previous year is positive. This gives 9,565 product-years for origins 2013 to 2023. The label is 1 if the compound annual growth from t to t+2 is at least 20% and the value never falls below its year-t value in between. The share of positives is 0.2368 overall, and varies by origin from 0.153 (2018) to 0.367 (2019).

Two checks protect against errors. A leakage test replaces all data after the origin year by random numbers and confirms that every feature stays exactly the same (it does, for the base and the rich features). A label recomputation checks the label independently from the raw panel (it matches). Both are in the stage R0 file.

## 2.8 Step B6 to B8: model runs, in stages

The runs were done in stages. An early reduced version ran the groups of models with small grids to find out what mattered. Then the final design was fixed in a plan file, with hypotheses, and rerun with five seeds and wider grids. The sequence was:

| Stage | What was done | Main result |
|---|---|---|
| Stage 1 | Panel, base features, first label | Leakage tests pass; Table 1 of data |
| Stage 2 | First model ladder, reduced settings | Models near chance; first view of weak signal |
| Stage 4 | Richer features (22), exchange rate, region shares, Taka value and Taka label | Richer features: PR-AUC gain +0.0003 to +0.011 over 7 models. Region and rate features add nothing. Taka label looks better only because its base rate is higher |
| Stage 5 and 6 | Code continuity; the FY2017-18 coverage drop | Edition changes do not drive the label; coverage drop investigated |
| Stage 7 | Label sensitivity grid (12 variants) | Signal is not a label artefact; filling the gap changes nothing; rules at chance |
| Stage 8 | Feature-group ablation | Macro year is not the source of the edge; no single group works alone |
| R0 | Final panel, label and leakage checks | All pass |
| R1 | Final ladder, 5 seeds, base/rich/pruned sets, wide grids (R1a linear and rules, R1b trees, R1c other models) | All models 1.03 to 1.17 lift |
| R5 | Bootstrap, Holm correction, calibration, shuffle baseline, tests of H1, H2, H3, H5 | See section 7 |
| R4 and R4b | Label grid (growth 20 to 50% by horizon 1 to 3), then AUC for each | Stricter labels rank better |
| R2 | Classical time series | At chance |
| R3 | Stacking, rank average, chapter intercepts | Rank average best, small gain |
| R6 and R7 | SHAP and partial dependence; ranked list for FY2025-26 | Section 8 |
| Base size | Minimum base value of US$30k, 100k, 300k, 1m | Result does not depend on the US$100k cut |

# 3. The target: what "high growth" means and why it is defined this way

## 3.1 The definition

For a product at origin year t, with value V(t):

- It is eligible if V(t) is at least US$100,000, the product has at least three positive years, and V(t-1) is positive.
- Its growth rate is the compound annual growth rate over two years: (V(t+2) / V(t)) to the power of one half, minus one.
- It is a high-growth product (label = 1) if that rate is at least 20% and V never falls below V(t) in year t+1 or t+2.

## 3.2 Why each part

- **Base of US$100,000.** A very small product can double from US$5,000 to US$10,000 because of one shipment. Such moves are noise, and policy cares little about them. A threshold also keeps the task focused on lines of some size. The sensitivity run (section 9.5) shows the result holds from US$30,000 to US$1 million.
- **Two-year horizon.** One year is too noisy. Longer horizons lose test years, because the outcome must have been observed. Two years leaves seven test origins.
- **20% a year.** It is a clear "fast growth" level (the value is 44% larger after two years), yet not so extreme that positives are scarce. About 24% of eligible product-years qualify. Section 9.3 shows what changes at 30%, 40% and 50%.
- **Never below the base.** A product that doubles and then collapses is not a durable success. The rule also avoids counting a one-year spike. (The sensitivity run without the rule gave a similar result.)
- **Eligibility of age at least 3.** At least three positive years are needed to compute a trend and a volatility.

## 3.3 A weakness of the definition

The label counts any recovery from a low value as growth. A product that fell from US$3 million to US$0.3 million and recovers to US$0.5 million does not meet the base rule (its t value must be the lowest in the window), but a product whose value at t is already low, because of last year's fall, and that rebounds, does. The FY2025-26 ranked list shows this: the top products are small lines that fell sharply last year (section 8.3). This is a result of how the label is defined, and a future label could require a minimum earlier level.

# 4. Features: what was used, why the set was enlarged, and what that achieved

## 4.1 Base set (30 features)

| Group | Features | Idea |
|---|---|---|
| Size and rank | log value (lv), share of total exports, size rank | Larger products grow more slowly in percentage terms |
| Growth history | 1- and 2-year growth, 3-year CAGR, volatility, trend slope, whether the previous window was high growth | Momentum or reversal |
| Markets | number of markets, change in it, largest-market share | Broad market base may signal durability |
| Age | years since first export, years active in last 5 | Young lines can grow faster |
| Chapter | growth of the HS chapter, 12 chapter dummies | Sector effects |
| Macro | export growth of the whole economy in that year | Common shocks |
| Missing flags | two indicators for missing growth values | Tells the model that a value was imputed |

## 4.2 Why the set was enlarged: the rich set (52 features)

The first model runs gave weak results. The natural question is whether the models simply lacked information. Economic-complexity research suggests that the structure of a product's markets and of its neighbouring products carries information that a single product's own history does not. Therefore 22 features were added from the country-by-product data and from the product hierarchy:

- **Market structure:** concentration (HHI) and its change, number of new and lost markets, share of value in newly entered markets, growth of the largest and of the three largest markets, and growth of the destination countries weighted by their importance for this product.
- **Trend shape:** growth three years ago, acceleration, ratio of the current value to the 3-year maximum, years since the peak, 5-year coefficient of variation, change in share.
- **Peers:** growth and share among peer products in the same HS-6 and HS-4 groups, rank within the chapter, and past high-growth rates of the chapter and the group.

All of them use only data up to the origin year, which was checked by the leakage test.

## 4.3 What the larger set achieved

The result is modest, and this is the honest answer to "why the features were increased and what happened".

- Stage 4: PR-AUC gain of +0.0003 to +0.011 over 7 models; 3 to 5 of 7 test origins were better with the new features.
- R1 and R5, paired comparison with the base set: ridge +0.023, random forest +0.049, XGBoost +0.002, LightGBM +0.037, CatBoost +0.029 (in lift). Only the random forest gain survives the multiple-comparison correction (+0.048, Holm p 0.007). The other gains are within noise.
- Rich features give the biggest benefit to the model that is most able to use many weakly informative features (random forest).

So the enlarged feature set helps a little. It does not change the picture: the best lift stays near 1.16.

## 4.4 The pruned set (49 features) and why it is not used for tests

An ablation showed that dropping age, the number of active years in the last five years (npos5) and chapter growth slightly raised lift. The "pruned" set is the rich set without those three. It was derived from the same test origins that are used for evaluation, so it can be optimistic. It is reported (CatBoost pruned 1.169, the best single configuration) but labelled exploratory and not used for hypothesis tests.

## 4.5 Features that were tested and left out

- **Region shares and exchange-rate features:** added in stage 4; they add nothing measurable. The exchange-rate table is a calendar-year approximation.
- **Taka value and Taka label:** the Taka-based label showed a higher PR-AUC (0.279 against 0.234), but only because its base rate is higher; the lift is not better.
- **Quantity:** mostly empty in the source tables.

## 4.6 What the models actually rely on (SHAP)

SHAP assigns each feature a contribution to each prediction. For LightGBM on the rich set (explained on origin 2023), the sum of the mean absolute SHAP values by group is: market structure 29.7%, growth history 23.1%, size 21.1%, peer products 12.3%, age 6.5%, macro year 3.8%, chapter dummies 3.5%. The largest single features were the size rank of the product inside its chapter (about 0.13), the share of value in newly entered markets (0.1205), age (0.0948), the number of new markets (0.0700) and the growth of peer products (0.0686). (The first two values were read from a partly cut screen and are approximate.)

![Figure 3. Share of total SHAP value by feature group (LightGBM, rich set).](../figures/fig5_shap_groups.png)

The partial-dependence effects are small: moving one feature from its 10th to its 90th percentile changes the mean predicted probability by only a few percentage points on a base of about 0.21. For example, the predicted probability falls from 0.231 to 0.196 as the size rank inside the chapter rises from 0.46 to 0.99, and rises from 0.193 to 0.234 as the share in new markets rises from 0 to 0.18. The macro year is not the source of the edge: dropping it costs only 0.006 to 0.008 in lift.

# 5. How the models were evaluated

## 5.1 The design: expanding window, seven test years

For each test origin o from 2017 to 2023, the models are trained only on origins up to o minus 2, so that no training label overlaps the outcome window of the test. Hyperparameters are chosen on the latest earlier origin only. The model then scores the products of origin o, and the scores are compared with the label observed two years later. The figure shows the idea. This mimics real use: at each date we only know the past.

![Figure 4. Expanding-window design: training years, origin year and outcome window for each test origin.](../figures/rep_expanding_window.png)

Random k-fold cross-validation was not used, because it would mix years and let the model learn from the future (see the reference to cross-validation for time series in the manuscript).

## 5.2 The metrics and why accuracy is not used as the headline

| Metric | What it measures | Chance level |
|---|---|---|
| Lift | PR-AUC (area under the precision-recall curve) divided by the share of positives. Rewards putting true positives near the top | About 1.03 (measured by shuffling labels) |
| AUC | Chance that a randomly chosen high-growth product is ranked above a randomly chosen non-growth product | 0.50 |
| Top-50 precision | Share of the 50 highest-scored products that were high growth | The prevalence, 23.4% |
| NDCG@50 | Ranking quality of the top 50, with credit for higher positions | Depends on prevalence |
| Brier score | Mean squared error of predicted probabilities | 0.192 for a constant forecast |

Plain accuracy (the share of correct yes/no calls) is misleading here. Only about 23% of products are high growth, so a model that says "no product will grow" is right 76.6% of the time and finds nothing. All models are below that figure when they flag the top 50 or the top fifth (67% to 75%). Accuracy is reported in the results only to show this.

## 5.3 The no-skill baseline: why lift 1.0 is not the right comparison

Lift is PR-AUC divided by prevalence. A random ranking has an expected lift near 1, but because PR-AUC is not linear in chance, the average over origins from a shuffled ranking is a little above 1. We measured this by shuffling the labels within each test origin: the mean lift is 1.026 (97.5th percentile about 1.07 to 1.085). Therefore the real effect of a model is its lift minus about 1.026, that is +0.12 to +0.15 for the best models.

## 5.3a Uncertainty and multiple testing

- **Chapter-clustered bootstrap.** Products in the same HS chapter are correlated. We resample whole chapters (2,000 replicates, the same draw for all models and origins) to get confidence intervals.
- **Origin-level bootstrap.** As a check we resample the seven test origins (10,000 draws). This captures year-to-year variation, which the chapter bootstrap understates.
- **Holm correction.** With 27 model rows, testing each at the 5% level would give many false findings. The Holm procedure adjusts the p-values. With 400 bootstrap replicates the smallest possible p-value (0.0025) times 27 was too large to be informative, so the test was rerun with 2,000 replicates.
- **Model confidence set** was not run: with seven test years it cannot separate models.

# 6. The models: how each works, why it was chosen, what it did

For each family we give the idea in plain words, how it was set up here, the result, and the reason for including it. The results are mean lift over the seven test origins (rich feature set unless stated).

![Figure 5. Lift by model (rich feature set); the dashed line is the shuffled-label no-skill level.](../figures/fig2_lift_by_model.png)

## 6.1 Group A: simple rules

**Idea.** A rule ranks products by one number without any learning: last-year growth (A2), 3-year growth (A1), whether the product was high growth in the previous window (A3), and size rank (A4).

**Why included.** They are the benchmark a policy analyst would use by eye ("look at what grew last year"). A learning model is only worth its complexity if it beats them.

**Result.** Lift 1.008 (A2), 0.985 (A1), 0.975 (A3) and 0.884 (A4). AUC 0.45 to 0.48, below 0.5. Momentum has no useful signal at this horizon; the size rule is below chance, which says that large products tend not to be fast growers. The best rule, last-year growth, has a bootstrap interval of 0.96 to 1.10 around chance.

## 6.2 Group B: classical time-series models

**Idea.** Treat the log-value history of each product as a time series, extend it two years, and take the forecast growth as the score.

- **Naive drift** extends the average yearly log change (whole history, or the last three years).
- **Exponential smoothing with a damped trend (ETS)** keeps weighted averages of the level and the trend, with the trend gradually fading.
- **ARIMA(1,1,0) with drift** models the first difference of the log value as an autoregressive process.

**Why included.** They are the standard forecasting tools, and past Bangladesh export studies use ARIMA and ETS. Reviewers expect them.

**Result.** Lift 0.965 to 1.042, AUC 0.47 to 0.52, top-50 precision 0.82 to 0.99 times the base rate. None is better than chance. There were 6,306 product-origin series and no fit failures. Extending a product's own trend does not identify the next fast growers.

**Why they fail.** Each series has only 4 to 14 yearly points, which is too short to estimate seasonal or complex patterns. The growth events are caused by factors outside the series, and a method that sees only the product's own history cannot see them.

## 6.3 Group C: logistic regression

**Idea.** A linear model: the log odds of high growth are a weighted sum of the features. It is fitted by maximum likelihood. It is the standard econometric classifier and is easy to interpret.

**Result.** The unpenalised "logit with all features" gets lift 1.149 and AUC 0.542.

## 6.4 Group D: regularised logistic regression (ridge and lasso)

**Idea.** The same linear model with a penalty on the size of the weights. The ridge penalty shrinks all weights; the lasso penalty also sets some to exactly zero. The penalty strength was chosen on the latest earlier origin (grid 0.01, 0.05, 0.2, 1).

**Why included.** With 52 features and about 9,500 rows, many correlated features, an unpenalised model overfits. A penalty is the standard remedy and matches the aim of a small stable signal.

**Result.** Ridge 1.159 (AUC 0.544) and lasso 1.158 (AUC 0.548). These are the best single model families together with CatBoost.

## 6.5 Group E: other standard ML models

- **Decision tree.** Splits the data repeatedly by threshold questions on the features. Easy to interpret but unstable. Lift 1.044, AUC 0.503: no better than chance.
- **k-nearest neighbours.** Scores a product by the share of high-growth products among the k most similar products in feature space (k of 30, 80, 150). Lift 1.031, AUC 0.502. With 52 features, "similar" is not well defined.
- **Support-vector machine.** Finds a boundary that separates classes with a wide margin (penalty C of 0.3 or 1 was tried). Lift 1.043, AUC 0.509. Sensitive to feature scaling and noise.
- **Multilayer perceptron (neural network).** Stacked layers of weighted sums and non-linear functions. Lift 1.100, AUC 0.532. With a small and noisy sample it cannot learn much beyond a linear model.

**Why included.** They represent the standard textbook range. Including them shows that the weak result is not a result of ignoring a popular method.

## 6.6 Group F: tree ensembles

**Idea.** A single tree is unstable. An ensemble averages many trees.

- **Random forest.** Builds many trees on random samples of rows and features, and averages them. Depths 4, 8, 12 were tried. Lift 1.138, AUC 0.547.
- **Gradient boosting.** Builds trees one after another, each fixing the errors of the previous ones. Lift 1.132.
- **XGBoost.** A fast, regularised implementation of gradient boosting (depths 2, 3, 5). Lift 1.142.
- **LightGBM.** Boosting with leaf-wise growth and histogram splitting (leaves 4, 8, 16, 31). Lift 1.144.
- **Extra trees.** Like random forest but with random split thresholds (leaf size 3, 10, 30). Lift 1.098.

**Why included.** Gradient-boosted trees are the strongest methods on tabular data in most applications and the main hypothesis H3 asks whether they beat ridge here. Tree ensembles also handle missing values and non-linear effects automatically.

**Result.** All are close to 1.14. The comparison with ridge gives differences between -0.021 and +0.002 (Holm p about 1): not better. Their probabilities are over-dispersed (Brier 0.183 to 0.198, near the constant forecast 0.18 to 0.19).

## 6.7 Group G: CatBoost and extras

- **CatBoost.** Boosting with "ordered" boosting, which reduces a kind of overfitting that arises when the same rows are used to build and to evaluate each tree. It works well on small data. Depths 3, 4, 6, five seeds. Lift 1.155 on the rich set, 1.169 on the pruned set (the best single configuration, AUC 0.554), and the best at strict labels (AUC up to 0.665).
- **Rank average.** Averages the percentile ranks of ridge, CatBoost, LightGBM, XGBoost and random forest. Lift 1.171 (1.196 over origins 2019 to 2023). Averaging many similar models reduces random errors; the gain over the best single model is +0.012.
- **Stacking.** Fits a logistic regression on the scores of the five base models, using earlier origins' out-of-sample scores. Lift 1.136, worse than the plain average: with only 2 to 5 earlier origins, learning the weights adds noise.
- **Chapter-intercept logit.** A ridge logit with a separate intercept (a penalised dummy) for every HS chapter, which approximates a random-intercept mixed model. Lift 1.168 against 1.160 for the same ridge code without chapters. Chapter effects are already captured by the other features.

## 6.8 Summary table of results

| Model | Lift | AUC | Top-50 precision |
|---|---|---|---|
| Ridge logit | 1.159 | 0.544 | 32.3% |
| Lasso logit | 1.158 | 0.548 | not computed |
| CatBoost | 1.155 | 0.545 | 32.3% |
| Logit (all features) | 1.149 | 0.542 | 32.6% |
| LightGBM | 1.144 | 0.537 | 32.6% |
| XGBoost | 1.142 | 0.540 | 32.9% |
| Random forest | 1.138 | 0.547 | 30.3% |
| Gradient boosting | 1.132 | 0.541 | not computed |
| MLP | 1.100 | 0.532 | not computed |
| Extra trees | 1.098 | 0.526 | not computed |
| Decision tree | 1.044 | 0.503 | not computed |
| SVM | 1.043 | 0.509 | not computed |
| k-NN | 1.031 | 0.502 | not computed |
| CatBoost, pruned set | 1.169 | 0.554 | 33.7% |
| Rank average of five | 1.171 | not computed | not computed |
| Damped ETS | 1.042 | 0.520 | 19.2% |
| Last-year growth rule | 1.008 | 0.480 | 21.1% |
| Chance | 1.026 | 0.500 | 23.4% |

The top-50 precision of damped ETS is its measured lift (0.819) times the 23.4% base rate. "Not computed" means the metric was not saved for that model in the classification run.

## 6.9 Models that were not used, and why

| Model or method | Why not used |
|---|---|
| LSTM, GRU, Transformer for sequences | Each product has at most 15 yearly points. Sequence networks need long series or very many series with shared structure. With 9,565 rows the risk of overfitting is large and the gain is unlikely. A GRU was listed as an optional extra and not run. |
| Seasonal models (seasonal ARIMA, Prophet) | The data are annual. There is no seasonality to model. |
| Vector autoregression for all products | Thousands of series and 15 time points; the model cannot be estimated. |
| Hierarchical forecast reconciliation | Needs consistent 2-, 4-, 6- and 8-digit tables. The scope became HS-8 only because the 6-digit sheet is inconsistent. It also forecasts values, not a high-growth label. |
| Graph neural networks, product-space relatedness | They need a network of product relatedness built from world trade data (many countries). Only Bangladesh data were available. This is a main future direction (section 10). |
| Matrix-completion recommender models | Need many countries and products to learn from; same reason. |
| Survival or hazard models | Possible, but the label is a fixed two-year event and the sample is small. Listed as future work. |
| Bayesian hierarchical models | Estimating chapter and product random effects with full uncertainty would be informative, but computationally heavier; a penalised approximation was used instead. |
| Deep tabular models (TabNet and similar) | Rarely beat boosted trees on small tabular data, and would not change the conclusion. |

# 7. Results in detail

## 7.1 Overall ranking skill (H1, H5)

All 27 model-and-feature-set rows have lift above the no-skill level 1.026. Each of them is significant after Holm correction (22 rows at p 0.013, decision tree and SVM at 0.027, k-NN at 0.022). The effect over chance is +0.12 to +0.15 for the best models. The four rules score 0.88 to 1.01, and the best rule has a lift of 1.008 (95% interval 0.96 to 1.10, p 0.23): no skill. Against that rule, CatBoost gains +0.153 (interval 0.05 to 0.28, Holm p 0.032), the only model for which H5 survives the correction. The origin-level bootstrap gives +0.153 (0.03 to 0.28) for CatBoost and a borderline +0.150 (-0.001 to 0.304) for ridge.

![Figure 6. Lift by test origin for CatBoost and ridge.](../figures/fig4_lift_by_origin.png)

The skill is not present in every year. For ridge the lift in the seven origins is 1.16, 1.09, 1.17, 1.26, 0.98, 1.13 and 1.31; for CatBoost 1.16, 1.03, 1.17, 1.22, 1.13, 1.14 and 1.28. The standard deviation across origins is 0.06 to 0.12.

## 7.2 Feature richness and model class (H2, H3)

Adding features raises lift by +0.000 to +0.049 depending on the model, and only the random forest gain is reliable. Boosted trees do not beat ridge. The pruned set is slightly better than the rich set (+0.006 to +0.019), none significant. Ensembling helps by +0.012. The conclusion for the paper is that the model class matters little; the data decide.

## 7.3 Stricter labels (H4)

The grid is growth thresholds of 20, 30, 40 and 50% a year crossed with horizons of 1, 2 and 3 years. At horizon 2, the lift of ridge rises from 1.135 (20%) to 1.227, 1.406 and 1.625 (50%). The AUC also rises (ridge 0.537 to 0.644; CatBoost 0.543 to 0.665), while the last-year growth rule stays at 0.47 to 0.48. This matters because the lift (PR-AUC divided by prevalence) tends to rise mechanically when the positive class gets rarer. AUC does not depend on prevalence, so the gain in AUC shows that very fast growers are genuinely easier to single out. The no-skill lift rises only slowly (1.030 to 1.060 at horizon 2), and the gap to it widens.

![Figure 7. Lift and AUC by growth threshold at the two-year horizon.](../figures/fig3_threshold_lift_auc.png)

The strict labels also have few positives per test origin (108 at 50% for horizon 2, 71 at 50% for horizon 3) and a much larger spread across years (standard deviation of ridge lift 0.27 at horizon 2 and 0.47 at horizon 3 for 50% growth, with 6 test origins at horizon 3). They are indicative, not firm.

| Horizon | Growth | Prevalence | No-skill lift | Ridge lift | CatBoost lift | Ridge AUC | CatBoost AUC |
|---|---|---|---|---|---|---|---|
| 1 | 20% | 0.338 | 1.017 | 1.134 | 1.143 | 0.547 | 0.545 |
| 1 | 50% | 0.207 | 1.029 | 1.437 | 1.520 | 0.633 | 0.649 |
| 2 | 20% | 0.234 | 1.030 | 1.135 | 1.133 | 0.537 | 0.543 |
| 2 | 30% | 0.185 | 1.034 | 1.227 | 1.240 | 0.569 | 0.579 |
| 2 | 40% | 0.149 | 1.044 | 1.406 | 1.421 | 0.605 | 0.624 |
| 2 | 50% | 0.120 | 1.060 | 1.625 | 1.639 | 0.644 | 0.665 |
| 3 | 20% | 0.177 | 1.035 | 1.209 | 1.228 | 0.557 | 0.568 |
| 3 | 50% | 0.080 | 1.086 | 1.783 | 1.643 | 0.636 | 0.658 |

## 7.4 Accuracy in classification terms

When the top 50 or the top fifth of scores is called positive:

- Plain accuracy is 0.67 to 0.75, below 0.766 for "predict none". Balanced accuracy is 0.51 to 0.52.
- Of the 50 flagged products each year, 32% to 34% become high growth (against a base rate of 23.4%). This is about 30 to 33% for the other model families.
- Those 50 contain only about 7% of all high-growth products each year (recall 0.074). The top fifth has precision 0.26 to 0.28 and recall 0.22 to 0.24.
- F1 is about 0.12 for the top 50 and about 0.24 to 0.25 for the top fifth.

## 7.5 Calibration

The predicted probabilities are over-dispersed. In the top fifth of CatBoost scores, the mean predicted probability is 0.378 and the observed rate is 0.280; in the bottom fifth the predicted rate is 0.147 and the observed rate 0.210. The top fifth is about 1.3 times as likely to be high growth as the bottom fifth. The Brier score is worse than a constant forecast (skill -0.04 for CatBoost and -0.09 for ridge), and recalibration with a logistic function fitted on the earlier origin does not fix it (skill -0.08 and -0.06), because the relation between score and outcome changes from year to year. The scores must be used for ranking only.

# 8. What the models tell us

## 8.1 Drivers

Section 4.6 gives the SHAP results. The model uses a wide mix of market structure, history and size, and no single feature dominates. Products with more recent market entry and a smaller size rank inside their chapter have somewhat higher scores.

## 8.2 Stability and track record

A rank average of ridge, CatBoost and LightGBM had a top-50 precision of 1.31 times the base rate on average over the seven test years, with values 0.91, 0.79, 1.69, 1.81, 1.25, 1.46 and 1.29 for the origins 2017 to 2023. In two years (2017 and 2018) it was no better than chance. The overlap of the top-50 lists of consecutive years is low (Jaccard 0.33, 0.28, 0.19, 0.15, 0.19, 0.18; mean 0.22). The models agree only partly: the share of the top 50 shared between ridge and CatBoost is 0.50, ridge and LightGBM 0.43, CatBoost and LightGBM 0.69.

## 8.3 The ranked list for FY2025-26

For the last origin (FY2025-26 to FY2027-28), 1,059 products were eligible. The ranked list is the rank average of ridge, CatBoost and LightGBM trained on all labelled origins. Of the top 50, 21 appear in the top 50 in all ten seed runs and 47 in at least half of them. The mean predicted probability of the top 50 is 0.40, 0.36 and 0.41 for the three models, against 0.235, 0.218 and 0.217 for all eligible products.

| Code | Product | FY2025-26 value (US$ million) | Last-year growth |
|---|---|---|---|
| 61151000 | Graduated compression hosiery | 0.36 | -71% |
| 62045100 | Skirts and divided skirts of wool | 0.23 | -79% |
| 61121900 | Track-suits of other textiles | 1.28 | -48% |
| 42032100 | Gloves, mittens and mitts for sports | 0.76 | -35% |
| 42023900 | Articles normally carried in the pocket | 0.94 | -61% |

The list is dominated by small garment and accessory lines (US$0.2 to 2.3 million) that fell sharply in the last year. The models favour rebounds from a low base, and the label counts such a rebound as growth. The list must therefore be read as a short list for expert review, and not as a list of emerging winners.

# 9. Robustness checks

## 9.1 Is the weak signal an artefact of the label?

The label sensitivity grid (stage 7: 12 variants, two fast models, base features) varied the growth threshold, the base size, the horizon, the never-below rule, training without the FY2015-16 years, and gap filling for FY2017-18. Model lift stayed at 1.05 to 1.3 except for the 50% label (1.5 to 1.6, noisy), and the last-year growth rule stayed at about 1.0. Filling the gap changed nothing. The weak signal is therefore not an artefact of the exact label.

## 9.2 Is it the macro year?

The feature-group ablation (stage 8) dropped one group at a time. Dropping the macro year costs only 0.006 to 0.008 lift; no single group works alone (lift 0.98 to 1.08); chapter, size and market features carry most of the thin edge (1.11 to 1.14 with all of them). The edge is spread over many weak features.

## 9.3 Stricter labels

Shown in section 7.3.

## 9.4 Region, Taka and exchange rate

None improved results (section 4.5).

## 9.5 Base size

Raising the minimum base value from US$30,000 to US$100,000, US$300,000 and US$1 million leaves model lift between 1.10 and 1.18 (AUC 0.52 to 0.56).

| Minimum base (US$) | Prevalence | Rows per origin | Ridge | LightGBM | XGBoost | CatBoost | Last-year growth rule |
|---|---|---|---|---|---|---|---|
| 30,000 | 0.239 | 1,077 | 1.145 | 1.156 | 1.148 | 1.184 | 0.992 |
| 100,000 | 0.234 | 901 | 1.135 | 1.119 | 1.128 | 1.133 | 1.008 |
| 300,000 | 0.229 | 727 | 1.170 | 1.140 | 1.141 | 1.174 | 1.060 |
| 1,000,000 | 0.217 | 536 | 1.167 | 1.104 | 1.103 | 1.127 | 1.147 |

For larger products the last-year growth rule catches up (1.147 at US$1 million), so the models add little over simple momentum among large products in this run. The advantage of the models is largest for small bases.

## 9.6 The data revision

Section 2.5: the exposed origins (2020 to 2023) do not have a lower lift than the unaffected ones (2017 to 2019).

# 10. Why the accuracy is not good, and how to make it better

## 10.1 Why the accuracy is modest

The best AUC is about 0.55, and the best lift about 1.16. This is a weak result, and the reasons fall into five groups. The first four are supported by the evidence in this study; the fifth is an interpretation.

1. **The information in the data is thin.** The data are annual values and a count of markets. They contain no price, no quantity, no tariff, no exchange rate by market, no firm information and no demand in the destination. Fast growth of a narrow product often starts with an event outside these fields. This is why very different models (linear, boosted, neural) all reach the same level: the limit is the information, not the algorithm.
2. **The sample is small and the outcome is rare and noisy.** There are about 9,565 rows from about 1,000 eligible products a year, with 23% positives. Only seven test years are available, and the lift varies from 0.98 to 1.31 across them. With a small sample, complex models cannot learn fine patterns, and the evaluation itself has wide uncertainty.
3. **The target is partly random.** A two-year growth over 20% a year of a small line can come from one new order. The label counts rebounds from a low base. Randomness of this kind sets a ceiling on what any model can do.
4. **The relationship changes over time.** The score-to-outcome relationship differs from year to year (the Platt recalibration trained on the previous year did not fix the probabilities; the 2019 to 2020 period includes the pandemic; the last years include a data revision). A model trained on the past is applied to a different regime.
5. **Possible data-quality effects.** The FY2017-18 gap, the HS edition changes and the FY2022-23 and FY2023-24 revision add noise to the labels. We checked that they do not explain the weak result, but they cannot be fully removed.

It is also important to see what the result does not mean. The models are not useless: the top 50 contain about 32% to 34% fast growers instead of 23%, and the effect is statistically significant. It means that the task is hard and that the claim should be modest.

## 10.2 Why more features and more models did not help much

We tested the idea that the models lacked information (the rich set) and that the model family was too simple (boosted trees, neural networks). Neither changed the result materially. When many different models and many feature sets all reach 1.10 to 1.17, the likely explanation is that the signal that can be extracted from this data is close to being exhausted. Further gains need new information, not new algorithms.

## 10.3 How to make it more accurate (future scope)

Ordered by expected benefit and effort.

**A. Add information that is missing (largest expected gain).**

- **World demand and competitor data.** Use global trade data (for example UN Comtrade) to build for every product the world import growth, the number of competing exporters, Bangladesh's share of world exports, the revealed comparative advantage and its change. Demand growth in the destination markets is a strong driver of export growth and is absent here.
- **Product relatedness (product space).** Build a network of how closely products are related from world trade data, and use "density" (how many related products Bangladesh already exports with advantage) as a feature. Past work shows this predicts new export products. It needs many countries, which is why it was out of scope here.
- **Prices and quantities.** Unit values separate price effects from volume effects and show whether growth is real.
- **Trade policy.** Tariff and preference data (for example duty-free access, the least developed country graduation of Bangladesh, trade agreements) and non-tariff measures.
- **Exchange rates and costs.** Real exchange rate, wage and energy costs by sector.
- **Firm-level data.** Number of exporting firms, entry and exit of firms and firm concentration, from customs records. Firm entry is often the immediate cause of product growth.

**B. Use data at a finer time resolution.** Monthly data (the project's Paper 7 builds a monthly hierarchical benchmark) gives 12 times as many points and shows the start of a surge earlier than annual data. Forecast models and sequence models (GRU, temporal convolution) become realistic with monthly series.

**C. Pool several countries.** Train on the trade data of many countries and apply the model to Bangladesh (transfer learning). More products and more years give the models enough data to learn patterns of product growth, and the 15-year limit disappears.

**D. Improve the target.**

- Require a minimum earlier level, so that rebounds from a low value are not counted, or define growth relative to the highest value of the last three years.
- Predict the growth rate itself (regression or quantile regression) and rank by predicted growth or by the probability of exceeding several thresholds, instead of one binary label.
- Use a survival or hazard model for the time until a product exceeds a size threshold.

**E. Improve the modelling.**

- Tune the hyperparameters more widely with nested time-ordered validation, and treat the feature-set choice (such as the pruned set) inside the validation, not on the test years.
- Fit a full Bayesian hierarchical model with random effects for chapter and group, which gives a principled uncertainty for each product.
- Use monotonic constraints and calibrated outputs (isotonic or Platt calibration within each training window, and a prospective calibration check).
- Use a larger set of test years (rolling origins on monthly data) to measure the skill more precisely, and use the model confidence set.
- Combine models with a simple average (as shown) once the base models are more diverse.

**F. Evaluate prospectively.** Publish the FY2025-26 short list and check it against the actual FY2027-28 data. This is the most convincing test and costs nothing.

**G. Check and improve the data.** Obtain the official EPB statement on the revised FY2022-23 and FY2023-24 figures, build a proper HS concordance across editions, identify the region code BL, and determine the cause of the FY2017-18 drop of codes.

## 10.4 What accuracy would be realistic?

It is not possible to promise a number. The comparison of labels suggests that when the aim is to find the very fastest growers (50% a year), AUC of 0.64 to 0.67 is already reached with this data. If the additions in A and B carry real information, the AUC on the 20% label might rise from 0.55 towards the 0.60s, as the stricter labels already show that the same data allow AUC 0.64 to 0.67 for the fastest growers; but this is a hypothesis to test, not a result.

# 11. Reproducibility, files and honest limits

## 11.1 How the numbers were produced

All model results come from interactive sessions in one Kaggle notebook. Saved-version runs (commits) stayed in Kaggle's queue earlier and were cancelled. The consequence is that the numbers have not yet been regenerated from a clean saved run, and several values in the results files were read from screenshots (marked in the files). A full regeneration test is the first thing to do before submission. The scripts are in `code/kaggle/` (nb01 to nb21). During the work, some scripts overwrote variable names used by others (T, M, grp); these were fixed in the files, and a clean rerun should be checked.

## 11.2 Main limitations of the study

- Seven test years; the chapter bootstrap understates year-to-year variation; the pruned set was chosen on the test years.
- Hyperparameter grids were small and fixed; the strict-label and base-size runs used base features and fast settings.
- The HS-8 history is affected by code changes, the FY2017-18 drop, and the FY2022-23 and FY2023-24 revision.
- A model confidence set and a full mixed-effects model were not run; the stacking and chapter-intercept results are simplified versions.
- A single country and a single data source.

## 11.3 Where everything is

| Item | File |
|---|---|
| Activity log, every step with status | `ACTIVITY_LOG.md` |
| Plan for the final runs and hypotheses | `outputs/plan_final_runs.md` |
| Result files per stage | `outputs/final_r0_panel_checks.md`, `final_r1a_linear_rules_results.md`, `final_r1b_trees_results.md`, `final_r1c_other_models_results.md`, `final_r5_tests_results.md`, `final_r4_labels_results.md`, `final_r4b_r5b_results.md`, `final_r2_timeseries_results.md`, `final_r3_extras_results.md`, `final_r6_r7_results.md`, `final_base_size_results.md`, `final_data_checks.md` |
| Earlier stage results | `outputs/stage1` to `stage8` result files |
| Notebook code | `code/kaggle/nb01` to `nb21` |
| Manuscript (IEEE Access style) | `manuscript/Paper3_Final.docx`, `Paper3_Final.pdf` |
| Claims, ethics and IEEE checklists | `manuscript/compliance_and_audit.md` |
| Presentation | `presentation/Paper3_Presentation.pptx`, `Paper3_Slides_short.pdf` |
| Figures | `figures/` |

## 11.4 Open items that only the researcher can close

1. The official EPB statement of the revision of FY2022-23 and FY2023-24.
2. The EPB data-collection method and terms of use (the EPB page could not be opened in the work environment).
3. Authors, funding, conflicts of interest and the tool-use disclosure in the form the journal requires; a similarity check.
4. The official IEEE Access template and the current journal rules.
5. A clean saved-version run of the whole pipeline.
6. Verification of a few references (the CatBoost reference, the print year of one article, dates of two press articles).

# Appendix A. Glossary

| Term | Meaning |
|---|---|
| HS-8 | The 8-digit product code of the Harmonized System as used by Bangladesh customs |
| Fiscal year (FY) | July to June; indexed here by its start year (FY2011-12 is 2011) |
| Origin year | The last year of information the model may use; the label looks two years ahead from it |
| High-growth label | At least 20% a year growth over two years, base value at least US$100,000, never below the base |
| Lift | PR-AUC divided by the share of positives; 1 means a random ranking |
| PR-AUC | Area under the precision-recall curve |
| AUC | Area under the ROC curve; the chance that a positive is ranked above a negative |
| Top-50 precision | Share of positives among the 50 highest-scored products |
| No-skill level | Metric value obtained when labels are shuffled; here lift 1.026 |
| Holm correction | A way to adjust p-values when many tests are made |
| Bootstrap | Repeated resampling of the data to estimate uncertainty |
| SHAP | A method that splits each prediction into contributions of the features |
| Leakage | Using information from after the prediction date; prevented by the leakage test |
| Calibration | Whether a predicted probability of 0.3 corresponds to 30% observed |
| Ridge, lasso | Logistic regression with a penalty on the size of the coefficients |

# Appendix B. Short explanation of each metric with an example

Suppose 1,000 products are eligible in a year and 240 of them turn out to be high growth (prevalence 24%). A random list of 50 products would contain about 12 high-growth products (24%). A list from a model with a top-50 precision of 32% contains 16. This is the "1.3 times" figure in the tables. The same model, called on all 1,000 products, finds 16 of the 240 high-growth products in its top 50, which is a recall of about 7%. If the model instead said "none will grow", it would be right on 760 of 1,000 products, which is the accuracy of 76%, and would find no high-growth products at all. This is why the study reports ranking metrics and why plain accuracy appears only to show that it is not useful.

# Appendix C. Time line of the main decisions

| Decision | Reason |
|---|---|
| Use Kaggle notebooks instead of the local computer | Windows policy blocked the Kaggle command line and one pandas library; the browser route worked and used a signed-in account |
| HS-8 only | The native 6-digit sheet was inconsistent; the 8-digit table is the finest unit and agrees with the 2- and 4-digit totals |
| Fix hypotheses and the final design before the final runs | Avoid choosing results after seeing them |
| Report lift against a shuffled baseline | Lift 1.0 is not the right chance level; the measured level is 1.026 |
| Chapter-clustered bootstrap and Holm correction | Products in a chapter are correlated; 27 models were tested |
| More bootstrap replicates (400 to 2,000) | With 400 replicates the corrected p-values could not fall below 0.067 |
| Treat the pruned set as exploratory | It was chosen using the test years |
| Drop hierarchical reconciliation | Scope became HS-8 only |
| Rank-average rather than a learned stack | Too few earlier origins to learn stacking weights |
| Describe the ranked list as a short list, not as winners | The top products are small lines that fell sharply and may rebound |
| Choose IEEE Access as target | It judges soundness rather than novelty, which suits an honest benchmark with a small effect |
