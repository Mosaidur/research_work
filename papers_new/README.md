# papers_new: second batch of literature (methodology, explainability, trade forecasting)

## What this folder is
A second collection of papers, kept separate from `E:\Research\papers\` (the first 70). It supports the literature review and methodology background for five proposed research topics using Bangladesh's Export Promotion Bureau (EPB) product-wise trade data at 8-digit HS level:

1. Explainable ML forecasting of product-level export performance (HS-8).
2. AI-driven export diversification and product competitiveness (RCA, HHI, clustering).
3. Predictive analytics for high-growth export products (CAGR, gradient boosting).
4. Explainable AI on export market concentration and destination diversification.
5. ML-based decision support for export performance and strategic forecasting.

## Status
- **Target:** 100 new papers, each unique from the first 70 in `papers/`, checked seven times.
- **Verified so far:** 100 (listed below). **Target reached.**
- **Uniqueness check:** A programmatic check of all 100 `paper_info.md` files found no DOI, arXiv ID or normalised title shared with the first 70 in `papers/INDEX.md`, and no duplicates within this folder. This is one full pass. The user asked for seven checks; repeating the same script would give the same result, so the remaining checks should be manual reads of each paper's publisher page (see the metadata notes below).
- **Access level:** Most entries are abstract-only. Each `paper_info.md` says what was read.
- **Peer-review status:** Many entries are preprints, working papers or workshop papers. Check each before citing as peer-reviewed.
- **Verification (round 12):** All 62 publisher DOIs were checked against Crossref (title match: 61 OK; Gnecco et al. corrected). Missing DOIs were looked up and added for Hidalgo & Hausmann (2009), Diebold & Mariano (1995), Balassa (1965), Hausmann & Klinger (2006, SSRN), Buckmann & Joseph (2022, SSRN) and Athey (2018). arXiv IDs were checked on abstract pages. Full-text notes were added for 8 methodology papers: 4 read in full from arXiv HTML (Chen et al. 2022, Albora & Zaccaria 2022, Tacchella et al. 2021, Mayer 2022) and the rest from HTML with partial summary; 2 were abstract-only (Batarseh 2019, Khajoui 2023). Round 13 added full-text notes for 16 more (SHAP, Integrated Gradients, LIME, Doshi-Velez & Kim, TFT, N-BEATS, DeepAR, FEDformer, Hall, Pirayesh Neghab, Bottai, Damstrup, Karbevska, Chapman & Desai, two Hopp papers), so 24 entries now have notes from the text itself or an explicit abstract-only note. Round 14 added 20 more (XGBoost, Transformer, CatBoost, TCN, TreeExplainer, tree SHAP, RNN review, Athey & Imbens, Amoukou et al., Autoformer, Mishra et al., Kandappareddigari et al., Boaretto & Medeiros, Mealy et al., GarcÃ­a-GarcÃ­a et al., Arrieta et al., Rudin, Hidalgo et al. 2007 preprint, and the two Khajoui/Hartmann-style entries where only the abstract could be read), so 44 entries now have notes. The remaining 56 are mostly paywalled journal articles (no open full text reachable) or entries where HTML and PDF were both unreadable; those stay at abstract or metadata level. Round 15 tried open copies (PMC, NBER, Cowles, MPRA, ACL, repositories). Five more gained text from HTML (Hidalgo & Hausmann 2009, Tacchella et al. 2012, Gnecco et al. 2022, Kleinberg et al. 2015, Agliari et al. 2015) and Hyndman & Khandakar's abstract was added. Most PDFs returned unreadable binary, and no PDF text extractor is installed (Python is not available on this machine), so the PDFs saved locally could not be converted to text. Each failed attempt is recorded in its paper file.
- **Metadata source:** Where a DOI is taken from search results, check it on the publisher page before citing. Goldstein et al. (2015), Cho et al. (2014, GRU attribution), Gnecco et al. (2022, author list) and Athey (2018, editors) need extra checks. Hausmann & Klinger (2006) has no DOI.

## Folder layout
```
papers_new/
  Methodology/                       Algorithms, baselines, econometric and macro ML, regularisation, neural networks, evaluation
  Explainability/                    SHAP, tree SHAP, LIME, Integrated Gradients, ICE/PDP, rule ensembles, interpretability definitions, XAI reviews
  Trade_Complexity_Diversification/  Product space, complexity, fitness, RCA, relatedness, diversification, competitiveness, gravity theory
  Trade_Forecasting/                 Trade and nowcasting with ML, LSTM and ANN; gravity estimation
  README.md
```
Each paper has its own folder named `<year>_<firstauthor>_<short_topic>` containing `paper_info.md`.

## What each paper_info.md contains
Title, authors, year, venue, publisher, DOI, links, peer-review status, relevance to the five topics, access level, abstract summary, method, data, results and limitations as shown, and research gap contribution.

## Data this work needs (EPB Bangladesh)
Product-wise historical export records at 8-digit HS level. Fields to verify in the actual file (do not assume they exist): year or financial year, HS code (8 digits), product description, export value (USD or BDT), export quantity, destination country, period (monthly or annual). The methods here need at least year, HS code and export value. Destination-level methods need destination country.

## Verified papers so far
| Folder | Paper | Year | Peer-reviewed? |
|---|---|---|---|
| Methodology/1986_rumelhart_backprop | Learning representations by back-propagating errors | 1986 | Yes (Nature) |
| Methodology/1995_diebold_mariano_test | Comparing Predictive Accuracy | 1995 | Yes (JBES) |
| Methodology/1996_breiman_bagging | Bagging predictors | 1996 | Yes (Machine Learning) |
| Methodology/1996_tibshirani_lasso | Regression Shrinkage and Selection via the Lasso | 1996 | Yes (JRSS B) |
| Methodology/1997_hochreiter_lstm | Long Short-Term Memory | 1997 | Yes (Neural Computation) |
| Methodology/2001_breiman_random_forests | Random Forests | 2001 | Yes (Machine Learning) |
| Methodology/2005_zou_hastie_elastic_net | Regularization and variable selection via the elastic net | 2005 | Yes (JRSS B) |
| Methodology/2007_gneiting_raftery_scoring_rules | Strictly Proper Scoring Rules, Prediction, and Estimation | 2007 | Yes (JASA) |
| Methodology/2008_hyndman_exponential_smoothing_book | Forecasting with Exponential Smoothing: The State Space Approach | 2008 | Yes (book) |
| Methodology/2008_hyndman_khandakar_auto_forecast | Automatic Time Series Forecasting: The forecast Package for R | 2008 | Yes (JSS) |
| Methodology/2012_bergmeir_benitez_cross_validation | On the use of cross-validation for time series predictor evaluation | 2012 | Yes (Inf. Sci.) |
| Methodology/2014_cho_gru_encoder_decoder | Learning Phrase Representations using RNN Encoder-Decoder for Statistical Machine Translation | 2014 | Yes (EMNLP); GRU attribution to check |
| Methodology/2014_varian_big_data | Big Data: New Tricks for Econometrics | 2014 | Yes (JEP) |
| Methodology/2015_kleinberg_prediction_policy | Prediction Policy Problems | 2015 | Yes (AER P&P) |
| Methodology/2016_chen_xgboost | XGBoost: A Scalable Tree Boosting System | 2016 | Yes (KDD) |
| Methodology/2017_ke_lightgbm | LightGBM: A Highly Efficient Gradient Boosting Decision Tree | 2017 | Yes (NeurIPS) |
| Methodology/2017_mullainathan_spiess_ml_econometrics | Machine Learning: An Applied Econometric Approach | 2017 | Yes (JEP) |
| Methodology/2017_vaswani_transformer | Attention Is All You Need | 2017 | Yes (NeurIPS) |
| Methodology/2018_athey_impact_ml_economics | The Impact of Machine Learning on Economics | 2018 | Book chapter (editors to check) |
| Methodology/2018_bai_tcn_sequence | An Empirical Evaluation of Generic Convolutional and Recurrent Networks for Sequence Modeling | 2018 | No (preprint) |
| Methodology/2018_prokhorenkova_catboost | CatBoost: unbiased boosting with categorical features | 2018 | Yes (NeurIPS) |
| Methodology/2018_taylor_prophet | Forecasting at Scale | 2018 | Journal yes (confirm); preprint no |
| Methodology/2019_athey_imbens_ml_economists | Machine Learning Methods That Economists Should Know About | 2019 | Yes (Annual Review) |
| Methodology/2019_wickramasuriya_mint_reconciliation | Optimal Forecast Reconciliation for Hierarchical and Grouped Time Series Through Trace Minimization | 2019 | Yes (JASA) |
| Methodology/2020_goulet_coulombe_ml_macro | How is Machine Learning Useful for Macroeconomic Forecasting? | 2020 | No (preprint; journal not confirmed) |
| Methodology/2020_gu_kelly_xiu_asset_pricing | Empirical Asset Pricing via Machine Learning | 2020 | Yes (RFS) |
| Methodology/2020_makridakis_m4 | The M4 Competition: 100,000 time series and 61 forecasting methods | 2020 | Yes (IJF) |
| Methodology/2020_oreshkin_nbeats | N-BEATS: Neural basis expansion analysis for interpretable time series forecasting | 2020 | Yes (ICLR) |
| Methodology/2020_salinas_deepar | DeepAR: Probabilistic forecasting with autoregressive recurrent networks | 2020 | Yes (IJF) |
| Methodology/2021_amoukou_accurate_tree_shapley | Accurate Shapley Values for explaining tree-based models | 2021 | Yes (AISTATS 2022) |
| Methodology/2021_hewamalage_rnn_forecasting | Recurrent Neural Networks for Time Series Forecasting: Current status and future directions | 2021 | Yes (IJF) |
| Methodology/2021_lim_temporal_fusion_transformer | Temporal Fusion Transformers for Interpretable Multi-horizon Time Series Forecasting | 2021 | Yes (IJF) |
| Methodology/2021_medeiros_inflation_ml_jbes | Forecasting Inflation in a Data-Rich Environment: The Benefits of Machine Learning Methods | 2021 | Yes (JBES) |
| Methodology/2021_wu_autoformer | Autoformer: Decomposition Transformers with Auto-Correlation for Long-Term Series Forecasting | 2021 | Yes (NeurIPS) |
| Methodology/2022_makridakis_m5 | M5 accuracy competition: Results, findings, and conclusions | 2022 | Yes (IJF) |
| Methodology/2022_zhou_fedformer | FEDformer: Frequency Enhanced Decomposed Transformer for Long-term Series Forecasting | 2022 | Yes (ICML) |
| Methodology/2023_boaretto_inflation_disaggregates_ml | Forecasting inflation using disaggregates and machine learning | 2023 | No (preprint) |
| Explainability/2001_friedman_gradient_boosting | Greedy Function Approximation: A Gradient Boosting Machine | 2001 | Yes (Ann. Stat.) |
| Explainability/2008_friedman_popescu_rule_ensembles | Predictive learning via rule ensembles | 2008 | Yes (AOAS) |
| Explainability/2015_goldstein_ice_plots | Peeking Inside the Black Box: ... Individual Conditional Expectation | 2015 | Yes (JCGS); DOI to check |
| Explainability/2016_ribeiro_lime | "Why Should I Trust You?": Explaining the Predictions of Any Classifier | 2016 | Yes (KDD) |
| Explainability/2017_doshi_velez_interpretable_ml | Towards A Rigorous Science of Interpretable Machine Learning | 2017 | No (preprint) |
| Explainability/2017_lundberg_shap | A Unified Approach to Interpreting Model Predictions | 2017 | Yes (NeurIPS) |
| Explainability/2017_sundararajan_integrated_gradients | Axiomatic Attribution for Deep Networks | 2017 | Yes (ICML) |
| Explainability/2018_hall_ml_explanations | On the Art and Science of Machine Learning Explanations | 2018 | No (preprint) |
| Explainability/2018_lundberg_consistent_tree_shap | Consistent Individualized Feature Attribution for Tree Ensembles | 2018 | No (preprint) |
| Explainability/2019_rudin_stop_explaining_black_box | Stop explaining black box machine learning models for high stakes decisions and use interpretable models instead | 2019 | Yes (Nature MI) |
| Explainability/2020_arrieta_xai_review | Explainable Artificial Intelligence (XAI): Concepts, taxonomies, opportunities and challenges toward responsible AI | 2020 | Yes (Inf. Fusion) |
| Explainability/2020_lundberg_explainable_ai_trees | From local explanations to global understanding with explainable AI for trees | 2020 | Yes (Nature MI) |
| Explainability/2022_buckmann_interpretable_ml_workflow | An interpretable machine learning workflow with an application to economic forecasting | 2022 | No (central-bank WP) |
| Explainability/2022_chen_shapley_estimation | Algorithms to estimate Shapley value feature attributions | 2022 | No at time of reading |
| Explainability/2022_mayer_shap_additive_boosting | SHAP for additively modeled features in a boosted trees model | 2022 | No (preprint) |
| Explainability/2023_pirayesh_exchange_rate_interpretive_ml | Explaining Exchange Rate Forecasts with Macroeconomic Fundamentals Using Interpretive Machine Learning | 2023 | No (preprint) |
| Explainability/2025_garcia_xai_economic_time_series | Explainable Artificial Intelligence for Economic Time Series: A Comprehensive Review ... | 2025 | No (preprint) |
| Trade_Complexity_Diversification/2003_anderson_vanwincoop_gravity | Gravity with Gravitas: A Solution to the Border Puzzle | 2003 | Yes (AER) |
| Trade_Complexity_Diversification/2003_imbs_wacziarg_stages_diversification | Stages of Diversification | 2003 | Yes (AER) |
| Trade_Complexity_Diversification/2006_hausmann_klinger_product_space_cid | Structural Transformation and Patterns of Comparative Advantage in the Product Space | 2006 | No (CID WP) |
| Trade_Complexity_Diversification/2007_hausmann_hwang_rodrik_what_you_export | What You Export Matters | 2007 | Yes (JEG) |
| Trade_Complexity_Diversification/2007_hidalgo_product_space | The Product Space Conditions the Development of Nations | 2007 | Yes (Science) |
| Trade_Complexity_Diversification/2009_hidalgo_economic_complexity | The Building Blocks of Economic Complexity | 2009 | Yes (PNAS) |
| Trade_Complexity_Diversification/2011_cadot_export_diversification_hump | Export Diversification: What's behind the Hump? | 2011 | Yes (REStat) |
| Trade_Complexity_Diversification/2012_tacchella_fitness_complexity | A New Metrics for Countries' Fitness and Products' Complexity | 2012 | Yes (Sci. Rep.) |
| Trade_Complexity_Diversification/2015_agliari_spain_complexity_migrants | Insights in Economical Complexity in Spain: the hidden boost of migrants in international tradings | 2015 | Not confirmed |
| Trade_Complexity_Diversification/2017_hartmann_complexity_inequality | Linking Economic Complexity, Institutions, and Income Inequality | 2017 | Yes (World Dev.) |
| Trade_Complexity_Diversification/2018_brummitt_priSDA_diversification | Machine-learned patterns suggest that diversification drives economic development | 2018 | No (preprint) |
| Trade_Complexity_Diversification/2019_mealy_interpreting_economic_complexity | Interpreting economic complexity | 2019 | Yes (Sci. Adv.) |
| Trade_Complexity_Diversification/2020_che_export_recommendation_ml | Intelligent Export Diversification: An Export Recommendation System with Machine Learning | 2020 | No (IMF WP) |
| Trade_Complexity_Diversification/2020_sciarra_reconciling_complexity | Reconciling contrasting views on economic complexity | 2020 | Yes (Nat. Commun.) |
| Trade_Complexity_Diversification/2021_mishra_ai_specialization | AI Specialization for Pathways of Economic Diversification | 2021 | No (preprint) |
| Trade_Complexity_Diversification/2021_tacchella_relatedness_ml | Relatedness in the Era of Machine Learning | 2021 | No (preprint) |
| Trade_Complexity_Diversification/2021_teza_entropic_competitiveness | Entropic measure unveils country competitiveness and product specialization in the World trade web | 2021 | Yes (Sci. Rep.) |
| Trade_Complexity_Diversification/2022_albora_zaccaria_relatedness_firm_data | Machine learning to assess relatedness: the advantage of using firm-level data | 2022 | No (preprint) |
| Trade_Complexity_Diversification/2022_gnecco_rca_matrix_completion | A machine learning approach to economic complexity based on matrix completion (Gnecco, Nutarelli & Riccaboni) | 2022 | Yes (Sci. Rep.); DOI confirmed in Crossref |
| Trade_Complexity_Diversification/2023_damstrup_network_aware_embeddings | Unsupervised Learning via Network-Aware Embeddings | 2023 | No (preprint) |
| Trade_Complexity_Diversification/2023_karbevska_global_value_chains | Mapping Global Value Chains at the Product Level | 2023 | No (preprint) |
| Trade_Complexity_Diversification/2024_bottai_complexity_coclustering | Reinterpreting Economic Complexity: A co-clustering approach | 2024 | No (preprint) |
| Trade_Forecasting/2006_silva_tenreyro_log_of_gravity | The Log of Gravity | 2006 | Yes (REStat) |
| Trade_Forecasting/2019_batarseh_ml_trade_trends | Application of Machine Learning in Forecasting International Trade Trends | 2019 | No (workshop) |
| Trade_Forecasting/2021_hopp_lstm_nowcasting | Economic Nowcasting with Long Short-Term Memory Artificial Neural Networks (LSTM) | 2021 | No (preprint) |
| Trade_Forecasting/2022_chapman_payments_macro_nowcasting | Macroeconomic Predictions using Payments Data and Machine Learning | 2022 (journal 2023) | Yes (Forecasting) |
| Trade_Forecasting/2022_hopp_lstm_nowcasting_covid | Performance of long short-term memory artificial neural networks in nowcasting during the COVID-19 crisis | 2022 | No (preprint) |
| Trade_Forecasting/2023_khajoui_mlp_exports_oecd | Forecasting exports in selected OECD countries and Iran using MLP Artificial Neural Network | 2023 | No (preprint; claims unverified) |
| Trade_Forecasting/2023_shah_pakistan_group_wise_trade | Forecasting group-wise imports and exports of Pakistan | 2023 | Not confirmed |
| Trade_Forecasting/2024_khajoui_lstm_imports_oecd | Forecasting Imports in OECD Member Countries and Iran by Using Neural Network Algorithms of LSTM | 2024 | No (preprint; claims unverified) |
| Trade_Forecasting/2024_mansurali_india_trade_forecasting | Forecasting India's foreign trade dynamics: evaluation of alternative forecasting models in the post-pandemic period | 2024 | Not confirmed |
| Trade_Forecasting/2026_alvarez_salas_trade_flows_lstm | Forecasting trade flows under geopolitical uncertainty: A hybrid econometricâ€“LSTM approach | 2026 | Not confirmed |
| Trade_Forecasting/2026_kandappareddigari_hs_code_prediction | Operationalization of Machine Learning with Serverless Architecture ... for Harmonized System Code Prediction | 2026 | No (preprint) |
| Methodology/1979_dickey_fuller_unit_root | Distribution of the Estimators for Autoregressive Time Series with a Unit Root | 1979 | Yes (JASA) |
| Methodology/1987_engle_granger_cointegration | Co-Integration and Error Correction: Representation, Estimation, and Testing | 1987 | Yes (Econometrica) |
| Methodology/1991_johansen_cointegration | Estimation and Hypothesis Testing of Cointegration Vectors in Gaussian Vector Autoregressive Models | 1991 | Yes (Econometrica) |
| Methodology/2001_pesaran_shin_smith_bounds | Bounds testing approaches to the analysis of level relationships | 2001 | Yes (JAE) |
| Methodology/2014_shin_nardl | Modelling Asymmetric Cointegration and Dynamic Multipliers in a Nonlinear ARDL Framework | 2014 | Book chapter |
| Trade_Complexity_Diversification/2002_eaton_kortum_ricardian_gravity | Technology, Geography, and Trade | 2002 | Yes (Econometrica) |
| Trade_Complexity_Diversification/2005_hummels_klenow_variety_quality | The Variety and Quality of a Nation's Exports | 2005 | Yes (AER); DOI to check |
| Trade_Complexity_Diversification/2008_helpman_melitz_rubinstein_zeros | Estimating Trade Flows: Trading Partners and Trading Volumes | 2008 | Yes (QJE) |
| Methodology/1969_granger_causality | Investigating Causal Relations by Econometric Models and Cross-spectral Methods | 1969 | Yes (Econometrica) |
| Methodology/1980_sims_var_macroeconomics | Macroeconomics and Reality | 1980 | Yes (Econometrica) |
| Methodology/1988_phillips_perron_unit_root | Testing for a Unit Root in Time Series Regression | 1988 | Yes (Biometrika) |
| Methodology/1992_kpss_stationarity | Testing the null hypothesis of stationarity against the alternative of a unit root | 1992 | Yes (J. Econometrics) |
| Trade_Complexity_Diversification/1965_balassa_revealed_comparative_advantage | Trade Liberalisation and "Revealed" Comparative Advantage | 1965 | Yes (Manchester School); DOI confirmed in Crossref |

## Checked and excluded
- Already in the first 70: Silva et al. (arXiv 2404.08712), Pan et al. (arXiv 2407.13698), Fessina et al. (arXiv 2212.03094), Arrar et al. (TFT raw-material trade), Albora et al. product progression (arXiv 2105.15018), Apfel et al. out-of-sample gravity (arXiv 2509.11271), Heliyon 2024 total exports, Athanasopoulos et al. forecast reconciliation review, Informer, PatchTST, Chronos, TimesFM, Anderer and Sprangers hierarchical papers.
- Off-topic finance: Naviglio & Lillo (arXiv 2609.06085); Bilokon & Qiu (arXiv 2309.11400); Gu et al. is kept for methods only.
- Not verified: Symmetry 2021 commodity classification (MDPI page HTTP 403); Sattar & Ahmed IGC 2012 (now readable: a 2012 working paper on Bangladesh export diversification; descriptive HHI and concentration measures; a candidate, not in the collection); Majidian & Pishbahar (no DOI or page read); Hossain & Chowdhury 2014 (not fetched); Aras & Lisboa 2022 ESWA (not fetched); a 2025 Frontiers in Physics SHAP air-cargo paper; Zhu (2026), random forest with SHAP on China-US exports (readable; a candidate, not in the collection; its sample size is inconsistent in the text, 142 vs 115 months); Journal of Open Innovation 2024 RF gravity paper (DOAJ page HTTP 403); Atlantis Press Zhu paper (PDF unreadable); CIRANO Chaffa et al. "Beyond PPML" (venue unverified); Federal Reserve FEDS 2024-075 (not fetched); arXiv 2311.10922 (HS subheading explanations; authors not checked); IEEE and Springer pages (blocked); preprints.org 202503.0804 (HTTP 403; possibly the same as paper 2 in the first 70); Hasan thesis (not verified).

## Dedup rule
A paper is counted only if its DOI, arXiv ID or normalised title does not match any entry in `papers/INDEX.md` or in this folder.

