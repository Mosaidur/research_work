# Stage 8: feature-group ablation (does the macro-year feature drive the models' edge?)

Source: Kaggle notebook `notebook92e433c5f9`, cell nb12 (`code/kaggle/nb12_feature_group_ablation.py`), interactive session, 2026-12-10. Output file on Kaggle: `feature_group_ablation_runs.csv`. Not run as a saved version.

Setup: base label (horizon 2, 20% CAGR, US$100k base, never below base), 30 base features, expanding window, test origins 2017 to 2023 (k = 7). Logistic regression (standardised, C=1) and LightGBM (150 trees, 8 leaves; average of 3 seeds), fixed settings, no tuning. Metric: mean PR-AUC divided by the origin's prevalence ("lift"; 1.0 = chance). `diff_vs_all` = mean paired difference against the full model; `better` = test origins (of 7) where the variant beats the full model. No significance tests.

Feature groups: macro (1 column: total export growth that year), chapter (12 chapter dummies), size (lv, share, rank_pct), age (age, npos5), momentum (g1, g2, cagr3, vol, slope, prev_hg, two missing flags), market (n_markets, d_markets, top_share), chgrowth (ch_growth). All 30 columns are covered by these groups.

## 1. Results

| Model | Variant | Lift | SD across origins | Diff vs full | Origins better than full |
|---|---|---|---|---|---|
| Logit | all features | 1.136 | 0.085 | 0.000 | |
| Logit | drop macro | 1.128 | 0.088 | -0.008 | 3 |
| Logit | drop chapter | 1.074 | 0.102 | -0.062 | 1 |
| Logit | drop size | 1.099 | 0.089 | -0.037 | 0 |
| Logit | drop age | 1.144 | 0.087 | +0.007 | 5 |
| Logit | drop momentum | 1.135 | 0.075 | -0.001 | 3 |
| Logit | drop market | 1.124 | 0.105 | -0.012 | 4 |
| Logit | drop chgrowth | 1.138 | 0.085 | +0.002 | 6 |
| Logit | only size | 1.028 | 0.076 | -0.108 | 0 |
| Logit | only age | 1.003 | 0.022 | -0.133 | 1 |
| Logit | only momentum | 1.018 | 0.110 | -0.118 | 0 |
| Logit | only market | 1.082 | 0.086 | -0.054 | 2 |
| Logit | only chapter | 1.039 | 0.094 | -0.097 | 1 |
| LightGBM | all features | 1.114 | 0.090 | 0.000 | |
| LightGBM | drop macro | 1.108 | 0.117 | -0.006 | 3 |
| LightGBM | drop chapter | 1.095 | 0.095 | -0.019 | 3 |
| LightGBM | drop size | 1.069 | 0.113 | -0.045 | 1 |
| LightGBM | drop age | 1.135 | 0.077 | +0.021 | 4 |
| LightGBM | drop momentum | 1.107 | 0.094 | -0.007 | 4 |
| LightGBM | drop market | 1.075 | 0.114 | -0.039 | 1 |
| LightGBM | drop chgrowth | 1.139 | 0.109 | +0.024 | 6 |
| LightGBM | only size | 1.046 | 0.078 | -0.068 | 3 |
| LightGBM | only age | 0.981 | 0.039 | -0.133 | 0 |
| LightGBM | only momentum | 1.058 | 0.146 | -0.056 | 2 |
| LightGBM | only market | 1.084 | 0.055 | -0.031 | 4 |
| LightGBM | only chapter | 1.041 | 0.088 | -0.073 | 1 |

## 2. Reading

- The macro-year feature is not the source of the edge. Dropping it costs 0.008 (logit) and 0.006 (LightGBM) of lift, within the 0.09 spread across origins and better than the full model in 3 of 7 origins. This matches the mechanics: within one test origin the macro value is the same for every product, so a logit cannot use it to rank products; it only acts as a year adjustment while training.
- No single group carries the signal. Each group alone gives lift 0.98 to 1.08, near chance; the full model reaches 1.11 to 1.14. The edge is thin and spread across groups.
- The groups whose removal costs most are chapter (logit -0.062), size (-0.037 logit, -0.045 LightGBM) and market (LightGBM -0.039). The market group alone is the best single group (logit 1.082, LightGBM 1.084). Pure momentum (g1, g2, cagr3 and related) alone is at chance for the logit (1.018), consistent with the last-year-growth rule being at chance in stage 7.
- Chapter identity matters: the logit loses the most without chapter dummies. This indicates that part of the edge is persistent differences between product groups in how often they become high-growth. That is a result to state carefully, since it describes the sample period and can change.
- Dropping age or ch_growth slightly improves lift (LightGBM +0.021 and +0.024, better in 4 and 6 of 7 origins). These gains are inside the noise, but they suggest pruning the feature set in the final run.
- Small differences (below about 0.05) cannot be told apart from noise with 7 test origins.

## 3. Decision and next steps

- Keep macro as a training-time year adjustment; do not present it as a predictor. Report this ablation table in the paper.
- Final runs: test a pruned feature set (without age and ch_growth) against the full set; add paired tests across origins (block bootstrap) before any claim.
- Open: the same ablation with the richer features; stricter labels (growth 40-50%, horizon 3) with the full ladder; classical time-series group; significance tests.
