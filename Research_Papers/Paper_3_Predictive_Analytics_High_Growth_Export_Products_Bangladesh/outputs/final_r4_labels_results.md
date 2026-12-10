# Stage R4: stricter and alternative labels (hypothesis H4)

Source: Kaggle notebook `notebook92e433c5f9`, cell nb16 (`code/kaggle/nb16_r4_labels.py`), interactive session, 2026-12-10 (261 s). Kaggle file: `r4_label_runs.csv`. Not a saved version.

Design: 12 labels = CAGR threshold g in {20%, 30%, 40%, 50%} x horizon h in {1, 2, 3} years; base size at least US$100,000 and never below base within the window (same eligibility as the main label). Features: the 30 base features (the rich features depend on h, base size and g and were not rebuilt for each label). Models: ridge logit (C chosen from {0.05, 1} on the latest earlier origin), LightGBM (5 seeds), XGBoost (5 seeds), CatBoost (3 seeds), seed-averaged; rules: A2 last-year growth, A1 past 3-year CAGR. Expanding window; test origins 2017 onwards; an origin is used only if the test set has at least 5 positives and the training set at least 10 (so k falls from 8 for h = 1 to 6 for h = 3 because the last origins lack observed outcomes). Lift = PR-AUC / prevalence, mean over origins. Permutation baseline: ridge scores with labels shuffled within each origin (100 repeats); `perm mean` is the average no-skill lift and `perm95` the average per-origin 95th percentile. Sanity check: the base label (h = 2, g = 20%) gives ridge 1.135, matching the R1 base-set value (1.136).

## Mean lift by label

| h | g | Origins (k) | Prevalence | Positives per origin | No-skill lift (perm mean) | Per-origin 95th pct of no-skill | Ridge | LightGBM | XGBoost | CatBoost | Rule A2 | Rule A1 | SD of ridge across origins | Origins where ridge beats its 95th pct |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0.2 | 8 | 0.338 | 310 | 1.017 | 1.091 | 1.134 | 1.139 | 1.146 | 1.143 | 1.013 | 0.984 | 0.066 | 6 of 8 |
| 1 | 0.3 | 8 | 0.286 | 262 | 1.019 | 1.107 | 1.231 | 1.230 | 1.243 | 1.279 | 1.039 | 0.980 | 0.103 | 8 of 8 |
| 1 | 0.4 | 8 | 0.243 | 223 | 1.024 | 1.137 | 1.321 | 1.352 | 1.355 | 1.400 | 1.059 | 0.992 | 0.104 | 8 of 8 |
| 1 | 0.5 | 8 | 0.207 | 190 | 1.029 | 1.149 | 1.437 | 1.456 | 1.478 | 1.520 | 1.096 | 1.013 | 0.121 | 8 of 8 |
| 2 | 0.2 | 7 | 0.234 | 210 | 1.030 | 1.155 | 1.135 | 1.119 | 1.128 | 1.133 | 1.008 | 0.985 | 0.085 | 4 of 7 |
| 2 | 0.3 | 7 | 0.185 | 167 | 1.034 | 1.171 | 1.227 | 1.192 | 1.191 | 1.240 | 1.032 | 0.996 | 0.091 | 6 of 7 |
| 2 | 0.4 | 7 | 0.149 | 134 | 1.044 | 1.211 | 1.406 | 1.329 | 1.384 | 1.421 | 1.059 | 0.976 | 0.214 | 5 of 7 |
| 2 | 0.5 | 7 | 0.120 | 108 | 1.060 | 1.251 | 1.625 | 1.534 | 1.620 | 1.639 | 1.079 | 0.974 | 0.266 | 7 of 7 |
| 3 | 0.2 | 6 | 0.177 | 156 | 1.035 | 1.180 | 1.209 | 1.296 | 1.271 | 1.228 | 0.971 | 1.000 | 0.073 | 4 of 6 |
| 3 | 0.3 | 6 | 0.129 | 114 | 1.048 | 1.230 | 1.338 | 1.367 | 1.372 | 1.416 | 1.029 | 1.087 | 0.167 | 5 of 6 |
| 3 | 0.4 | 6 | 0.100 | 88 | 1.067 | 1.284 | 1.551 | 1.441 | 1.532 | 1.577 | 1.077 | 1.053 | 0.315 | 5 of 6 |
| 3 | 0.5 | 6 | 0.080 | 71 | 1.086 | 1.373 | 1.783 | 1.492 | 1.622 | 1.643 | 1.103 | 1.055 | 0.473 | 5 of 6 |

## Precision in the top 50 (lift over the label's prevalence, mean over origins)

| h | g | Ridge | LightGBM | XGBoost | CatBoost | Rule A2 |
|---|---|---|---|---|---|---|
| 1 | 0.2 | 1.310 | 1.205 | 1.235 | 1.194 | 0.979 |
| 1 | 0.3 | 1.461 | 1.376 | 1.379 | 1.455 | 1.046 |
| 1 | 0.4 | 1.571 | 1.526 | 1.626 | 1.622 | 1.168 |
| 1 | 0.5 | 1.723 | 1.628 | 1.656 | 1.763 | 1.279 |
| 2 | 0.2 | 1.374 | 1.201 | 1.188 | 1.130 | 0.941 |
| 2 | 0.3 | 1.423 | 1.265 | 1.264 | 1.255 | 1.094 |
| 2 | 0.4 | 1.733 | 1.553 | 1.477 | 1.631 | 1.231 |
| 2 | 0.5 | 1.873 | 1.828 | 2.151 | 1.827 | 1.214 |
| 3 | 0.2 | 1.376 | 1.507 | 1.422 | 1.343 | 0.795 |
| 3 | 0.3 | 1.676 | 1.312 | 1.486 | 1.602 | 0.862 |
| 3 | 0.4 | 1.853 | 1.413 | 1.719 | 1.862 | 0.968 |
| 3 | 0.5 | 2.168 | 1.722 | 1.895 | 1.628 | 1.069 |

## Reading (H4: stricter labels give higher lift)

- Lift rises with the growth threshold at every horizon and for every model. At h = 2 the ridge goes from 1.135 (g = 20%) to 1.625 (g = 50%); at h = 1 from 1.134 to 1.437; at h = 3 from 1.209 to 1.783. Models at g = 40 to 50% reach 1.4 to 1.8 against no-skill levels of 1.02 to 1.09, and the models beat the best rule (A2 at 1.01 to 1.10) by about 0.3 to 0.7. Precision in the top 50 reaches 1.7 to 2.2 times the base rate at g = 50%.
- Longer horizons at a fixed threshold also tend to give higher lift (h = 3 against h = 2 at g = 20%: 1.209 against 1.135 for ridge, LightGBM 1.296 against 1.119); this is less consistent for g >= 40%.
- The no-skill level also rises as the label gets rarer (1.017 to 1.086; per-origin 95th percentile 1.09 to 1.37), so lift above 1.0 overstates the gain. Compared with the no-skill mean, the excess lift of the ridge grows from about 0.1 (h = 2, g = 20%) to about 0.57 (h = 2, g = 50%).
- Caution 1, a mechanical component: average precision divided by prevalence tends to increase when the positive class becomes rarer, even for a ranker of unchanged quality. The rise in lift therefore does not by itself show that the rarer labels are easier to predict; AUC (which does not depend on prevalence) was not computed in this run and should be added before any claim of improved forecastability.
- Caution 2, noise: the number of positives per test origin falls to 71 to 108 at g = 50%, and the SD of the ridge lift across origins rises from 0.07 to 0.27 (h = 2) and 0.47 (h = 3, k = 6). The 50% labels are the least stable.
- Caution 3, the labels share a design: all use the same eligibility and features, and the horizon-3 variants drop the most recent origins (k = 6).
- The ridge beats its own per-origin 95th-percentile no-skill level in 4 to 8 of the origins for every label; for the strict labels 5 to 8 of 6 to 8 origins.
- The rules remain at 0.97 to 1.10 for every label, so the weak-momentum finding holds across label definitions.
- Consistent with stage 7: the 50% growth threshold (h = 2) gave logit 1.62 and LightGBM 1.53 there; here ridge 1.625, LightGBM 1.534, with the same noise warning.

## Decision

- Keep the base label (h = 2, g = 20%) as the primary result and report this grid as a robustness table with the no-skill baseline and the number of positives per origin.
- H4 is supported in the sense stated (higher lift, with higher but smaller-in-comparison no-skill level) and flagged as partly mechanical until AUC and a prevalence-matched comparison are shown.
- Add AUC and a recalibrated-score comparison for the 12 labels (short rerun, about 5 minutes) before the robustness table goes into the paper.
- Not run here: the Taka label and base-size variants (US$30k, 300k, 1m, tested in stage 7 with fast models: base size matters little), richer features for the stricter labels.
