# Stage 7: label sensitivity grid (indicative)

Source: Kaggle notebook `notebook92e433c5f9`, cell nb11 (`code/kaggle/nb11_label_sensitivity.py`), interactive session, 2026-12-10. Output file on Kaggle: `label_sensitivity_runs.csv`. Not run as a saved version.

Design limits (read before using the numbers):
- Two fast models with fixed settings and no tuning: logistic regression (standardised, C=1) and LightGBM (150 trees, 8 leaves). One rule: rank by last-year growth (g1).
- Base feature set only (28 features plus two missing-value flags); the richer set is not used here.
- Test origins 2017 onward, expanding window; training rows are origins at least h years before the test origin. The number of test origins k is 5 to 8, so the mean has wide spread.
- Metric: PR-AUC divided by that origin's prevalence ("lift"; 1.0 = no better than chance), averaged over test origins. sd = standard deviation of the logit lift across origins. No significance tests.
- Not run: with and without FY2022-23 (removing a middle year breaks the time sequence; needs a different design).

## 1. Mean PR-AUC lift over prevalence (higher is better)

| Variant | Rule: last-year growth | Logit | LightGBM | Mean prevalence | Test origins | SD of logit lift | Precision@50 lift, LightGBM |
|---|---|---|---|---|---|---|---|
| Base: horizon 2, growth 20%, base US$100k | 1.008 | 1.136 | 1.102 | 0.234 | 7 | 0.085 | 1.265 |
| Growth 10% | 0.983 | 1.103 | 1.081 | 0.295 | 7 | 0.101 | 1.111 |
| Growth 30% | 1.032 | 1.225 | 1.195 | 0.185 | 7 | 0.091 | 1.271 |
| Growth 50% | 1.079 | 1.622 | 1.531 | 0.120 | 7 | 0.265 | 1.815 |
| Base size US$30k | 0.992 | 1.143 | 1.164 | 0.239 | 7 | 0.063 | 1.394 |
| Base size US$300k | 1.060 | 1.171 | 1.136 | 0.229 | 7 | 0.107 | 1.081 |
| Base size US$1m | 1.147 | 1.167 | 1.103 | 0.217 | 7 | 0.148 | 1.140 |
| Horizon 1 | 1.013 | 1.130 | 1.141 | 0.338 | 8 | 0.067 | 1.289 |
| Horizon 3 | 0.971 | 1.215 | 1.301 | 0.177 | 6 | 0.071 | 1.498 |
| No "never below base" rule | 1.013 | 1.157 | 1.140 | 0.283 | 7 | 0.087 | 1.249 |
| Train without origins 2015-16 | 1.000 | 1.054 | 1.070 | 0.257 | 5 | 0.062 | 1.149 |
| One-year gaps filled by interpolation | 1.048 | 1.130 | 1.123 | 0.233 | 7 | 0.089 | 1.256 |

## 2. Mean PR-AUC (not lift; depends on prevalence)

| Variant | LightGBM | Logit | Rule |
|---|---|---|---|
| Base | 0.259 | 0.267 | 0.231 |
| Growth 10% | 0.321 | 0.328 | 0.285 |
| Growth 30% | 0.220 | 0.227 | 0.187 |
| Growth 50% | 0.184 | 0.194 | 0.126 |
| Base size US$30k | 0.279 | 0.274 | 0.234 |
| Base size US$300k | 0.260 | 0.265 | 0.233 |
| Base size US$1m | 0.237 | 0.248 | 0.234 |
| Horizon 1 | 0.378 | 0.379 | 0.339 |
| Horizon 3 | 0.230 | 0.215 | 0.169 |
| No never-below rule | 0.321 | 0.326 | 0.282 |
| Train without origins 2015-16 | 0.272 | 0.270 | 0.251 |
| Gaps filled | 0.260 | 0.264 | 0.238 |

## 3. Reading

- The weak signal is not a quirk of the label. In every variant the models stay in the 1.05 to 1.3 lift range, except the 50% growth variant. Raw PR-AUC moves with prevalence (horizon 1 and the 10% growth variants look better only because positives are more common), which is why lift is the fair comparison.
- The simple rule "rank by last year's growth" is at chance in most variants (lift 0.97 to 1.08; 1.008 in the base case). Last year's growth does not predict next-two-year growth here. The models beat it by roughly 0.1 to 0.15 in lift, so what they learn is mostly in the other features (size, age, market count, chapter, macro year), not momentum.
- Rarer, stricter labels give higher lift (growth 50%: logit 1.62, LightGBM 1.53; horizon 3: LightGBM 1.30) but with a much larger spread across origins (growth 50%: sd 0.265, with 12% prevalence); this is consistent with a better ranking of a smaller set of strong growers, but the evidence is thin and not tested.
- Base size matters little (1.14 to 1.17 for the logit). Dropping the "never below base" rule changes lift by 0.02 and raises prevalence to 0.283.
- The FY2017-18 gap check is not a driver: filling one-year gaps leaves lift unchanged (1.130 against 1.136). Training without origins 2015-16 lowers lift (1.05), but it removes training years and cuts the test origins to 5, so this variant shows the cost of less training data, not an effect of the gap.
- Differences between variants of 0.02 to 0.05 are inside the spread across origins (sd 0.06 to 0.15), so only the large moves (growth 50%, horizon 3 with LightGBM) are worth following up.

## 4. Decision and next steps

- Keep the base label (horizon 2, 20% CAGR, US$100k, never below base) as the primary definition, and report this grid as a sensitivity table. Report lift, not only PR-AUC.
- Follow up the stricter labels: a growth 40% and 50% run with the richer features, the full model ladder and 5 seeds, plus uncertainty (block bootstrap over origins) before claiming any gain.
- Because the last-year-growth rule is at chance, add a check on whether the models' edge comes from the macro-year feature (which varies only by origin); run without `macro`.
- Open: FY2022-23 with/without design; a classical time-series group (B); final runs and significance tests.
