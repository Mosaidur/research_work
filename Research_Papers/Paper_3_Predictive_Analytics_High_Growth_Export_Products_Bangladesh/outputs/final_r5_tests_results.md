# Stage R5: tests on the R1 predictions (2,000 bootstrap replicates)

Source: Kaggle notebook `notebook92e433c5f9`, cell nb15 (`code/kaggle/nb15_r5_tests.py`), interactive session, 2026-12-10. A first pass with 400 replicates gave the same intervals to within about 0.01 and the same conclusions; only the Holm columns changed, because 400 replicates cannot give p below 0.0025. Input: seed-averaged test scores from R1a, R1b and R1c (`r1_preds_*.csv.gz`) plus the four rules recomputed from the panel. Not a saved version.

Method: for each model, lift = PR-AUC / prevalence per test origin (2017 to 2023), averaged over origins. Uncertainty by a chapter-clustered bootstrap: HS chapters are resampled with replacement (the same draw for every origin and model, so paired differences are valid); 2,000 replicates; percentile 95% intervals. One-sided p = share of replicates on the unfavourable side (+1 in numerator and denominator; smallest possible 0.0005). Holm correction within each hypothesis family (27 tests for H1, 13 for H5, 7 for H2, 5 for H3).

What the bootstrap does not capture: it resamples products (by chapter) within the 7 origins, not the origins, so it does not reflect year-to-year instability (the across-origin SD of lift is 0.06 to 0.12). The intervals are narrower than a full account of uncertainty; year-level evidence is in the R1 tables. A test-origin (block) bootstrap and a model confidence set are not done.

## H1: do the models beat chance? (lift against 1.0)

All 27 model rows have a 95% interval above 1.0 and a Holm-adjusted p below 0.05:

| Group | Unadjusted p (lift <= 1) | Holm p |
|---|---|---|
| 22 rows (linear, boosted trees, random forest, gradient boosting, extra trees, base/rich/pruned) | 0.0005 to 0.001 | 0.013 |
| Decision tree, SVM | 0.0135 | 0.027 |
| k-NN | 0.0075 | 0.022 |

Lift and 95% interval for the main models (rows read from the output; the two highest rows, CatBoost and LightGBM on the pruned set, were about 1.175 and 1.173 with p = 0.0005 and Holm 0.013):

| Model, set | Lift | 95% CI |
|---|---|---|
| Ridge, pruned | 1.168 | 1.099 to 1.309 |
| XGBoost, pruned | 1.168 | 1.118 to 1.275 |
| Lasso, pruned | 1.164 | 1.104 to 1.297 |
| CatBoost, rich | 1.161 | 1.127 to 1.262 |
| Logit, pruned | 1.161 | 1.100 to 1.285 |
| Ridge, rich | 1.159 | 1.092 to 1.305 |
| Lasso, rich | 1.158 | 1.096 to 1.301 |
| LightGBM, rich | 1.154 | 1.109 to 1.258 |
| XGBoost, rich | 1.149 | 1.102 to 1.261 |
| Logit, rich | 1.149 | 1.082 to 1.284 |
| Random forest, pruned | 1.147 | 1.123 to 1.255 |
| Random forest, rich | 1.140 | 1.113 to 1.241 |
| Gradient boosting, rich | 1.138 | 1.097 to 1.249 |
| Logit, base | 1.137 | 1.073 to 1.259 |
| Ridge, base | 1.136 | 1.077 to 1.253 |
| CatBoost, base | 1.131 | 1.105 to 1.218 |
| MLP, rich | 1.124 | 1.070 to 1.261 |
| LightGBM, base | 1.113 | 1.086 to 1.193 |
| Extra trees, rich | 1.099 | 1.073 to 1.206 |
| Random forest, base | 1.091 | 1.071 to 1.175 |
| Decision tree, rich | 1.046 | 1.010 to 1.124 |
| SVM, rich | 1.043 | 1.006 to 1.134 |
| k-NN, rich | 1.031 | 1.009 to 1.117 |

Rules: A2 last-year growth 1.008 (0.958 to 1.103, p = 0.23); A1 past 3-year CAGR 0.985 (0.946 to 1.069, p = 0.47); A3 previous label persists 0.975 (0.934 to 1.056, p = 0.60); A4 size rank 0.884 (0.852 to 0.971), below chance.

## Shuffle check (labels permuted within each origin, 200 repeats)

| Model (rich set) | Mean lift | 2.5% to 97.5% |
|---|---|---|
| CatBoost | 1.026 | 0.979 to 1.072 |
| Ridge | 1.026 | 0.975 to 1.085 |
| LightGBM | 1.027 | 0.979 to 1.078 |

The no-skill level of this lift measure is about 1.026, with a 97.5% point of 1.07 to 1.085. "Beats chance" in H1 is measured against 1.0; the stricter comparison against the permutation level leaves the best models above it (lower interval ends 1.09 to 1.13) but not the weaker ones (decision tree, SVM, k-NN, extra trees, base random forest and base linear models have lower ends of 1.01 to 1.08). The real effect for the better models is about +0.12 to +0.15 over the no-skill level. The paper should report lift against its permutation baseline.

## H5: model (rich set) minus last-year-growth rule

| Model | Difference | 95% CI | p (<= 0) | Holm p |
|---|---|---|---|---|
| CatBoost | +0.153 | 0.051 to 0.281 | 0.0025 | 0.032 |
| Random forest | +0.131 | 0.032 to 0.259 | 0.005 | 0.060 |
| Lasso | +0.149 | 0.028 to 0.305 | 0.0085 | 0.094 |
| LightGBM | +0.145 | 0.030 to 0.271 | 0.0095 | 0.095 |
| Ridge | +0.150 | 0.021 to 0.313 | 0.011 | 0.099 |
| Gradient boosting | +0.129 | 0.021 to 0.264 | 0.0115 | 0.099 |
| XGBoost | +0.141 | 0.025 to 0.271 | 0.0125 | 0.099 |
| Logit | +0.140 | 0.010 to 0.293 | 0.019 | 0.114 |
| MLP | +0.116 | -0.001 to 0.258 | 0.0265 | 0.132 |
| Extra trees | +0.091 | -0.009 to 0.229 | 0.038 | 0.152 |
| Decision tree | +0.038 | -0.067 to 0.141 | 0.234 | 0.690 |
| SVM | +0.034 | -0.061 to 0.150 | 0.230 | 0.690 |
| k-NN | +0.023 | -0.073 to 0.136 | 0.291 | 0.690 |

Eight models have intervals above zero and unadjusted p below 0.02. After Holm correction only CatBoost is below 0.05 (0.032); random forest (0.060) and the others (0.09 to 0.11) are borderline. H5 is supported for CatBoost and is suggestive (point differences of 0.13 to 0.15, intervals above zero) for the linear and boosted models.

## H2: rich features minus base features

| Model | Difference | 95% CI | p (<= 0) | Holm p |
|---|---|---|---|---|
| Random forest | +0.048 | 0.018 to 0.092 | 0.001 | 0.007 |
| LightGBM | +0.040 | -0.012 to 0.096 | 0.059 | 0.354 |
| CatBoost | +0.030 | -0.007 to 0.071 | 0.063 | 0.354 |
| Lasso | +0.031 | -0.032 to 0.108 | 0.159 | 0.478 |
| Ridge | +0.023 | -0.015 to 0.068 | 0.107 | 0.430 |
| Logit | +0.012 | -0.026 to 0.041 | 0.235 | 0.478 |
| XGBoost | 0.000 | -0.039 to 0.051 | 0.450 | 0.478 |

Only the random forest shows a clear gain that survives correction. For the other six models the difference is zero or positive but not distinguishable from zero. H2 is partly supported: the richer features help, mostly for the random forest, and the effect is small.

## Exploratory: pruned minus rich

Differences +0.006 to +0.019 for all seven models; every interval includes zero (smallest p: LightGBM 0.087, CatBoost 0.085, random forest 0.098). No claim; the pruned set was derived from the stage 8 ablation on the same test origins.

## H3: tree ensembles minus ridge (rich set)

| Model | Difference | 95% CI | p (<= 0) | Holm p |
|---|---|---|---|---|
| CatBoost | +0.002 | -0.072 to 0.077 | 0.403 | 1.0 |
| LightGBM | -0.005 | -0.107 to 0.082 | 0.523 | 1.0 |
| XGBoost | -0.010 | -0.118 to 0.084 | 0.534 | 1.0 |
| Random forest | -0.019 | -0.104 to 0.069 | 0.584 | 1.0 |
| Gradient boosting | -0.021 | -0.105 to 0.057 | 0.618 | 1.0 |

H3 is not supported: no tree ensemble differs from regularised logistic regression.

## Calibration (pooled over test origins, by score quintile; base rate about 0.24)

| Quintile | CatBoost mean score | CatBoost observed rate | Ridge mean score | Ridge observed rate |
|---|---|---|---|---|
| 1 (lowest) | 0.147 | 0.210 | 0.124 | 0.192 |
| 2 | 0.198 | 0.201 | 0.177 | 0.218 |
| 3 | 0.236 | 0.230 | 0.213 | 0.237 |
| 4 | 0.280 | 0.246 | 0.255 | 0.247 |
| 5 (highest) | 0.378 | 0.280 | 0.352 | 0.273 |

The ordering is right but predicted probabilities are too spread out: the top quintile is observed at 0.27 to 0.28 while predicted at 0.35 to 0.38. The top quintile is about 1.3 times as likely to be high-growth as the bottom. Present the scores as rankings; recalibrate (isotonic or Platt, fitted on an earlier origin) before any probability statement.

## Reading against the pre-registered hypotheses

- H1: supported for all 27 models (Holm p below 0.03), with a smaller effect against the permutation baseline.
- H2: partly supported (random forest only after correction).
- H3: not supported.
- H4 (stricter labels give higher lift): not tested in this stage; planned for R4.
- H5: supported for CatBoost after correction; suggestive for the other linear and boosted models.
- Effect size: about +0.12 to +0.15 lift over the no-skill level; top-quintile rate about 1.3 times the bottom. A real but modest signal.

## Still open for R5

Model confidence set; block bootstrap over test origins; Brier skill score and recalibration.
