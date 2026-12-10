# Base-size robustness (nb21)

Source: Kaggle live session, 2026-12-10, `code/kaggle/nb21_base_size.py` (82 s); file on Kaggle `r_base_size.csv`. Horizon 2, growth 20%, base features, mean over test origins 2017 to 2023, minimum base value US$30k, 100k, 300k, 1m. Values read from the notebook output.

| Min base (US$) | Prevalence | Rows per origin | Ridge lift | LightGBM | XGBoost | CatBoost | Rule A2 | Rule A1 | Ridge AUC | CatBoost AUC | A2 AUC |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 30,000 | 0.239 | 1,077 | 1.145 | 1.156 | 1.148 | 1.184 | 0.992 | 0.985 | 0.544 | 0.555 | 0.475 |
| 100,000 | 0.234 | 901 | 1.135 | 1.119 | 1.128 | 1.133 | 1.008 | 0.985 | 0.537 | 0.543 | 0.480 |
| 300,000 | 0.229 | 727 | 1.170 | 1.140 | 1.141 | 1.174 | 1.060 | 1.039 | 0.540 | 0.546 | 0.492 |
| 1,000,000 | 0.217 | 536 | 1.167 | 1.104 | 1.103 | 1.127 | 1.147 | 1.080 | 0.530 | 0.528 | 0.499 |

Reading: model lift stays between 1.10 and 1.18 for every base size, with AUC 0.52 to 0.56, so the result does not depend on the US$100,000 cut. The gap to the rules narrows as the base rises: at US$1m the last-year-growth rule reaches 1.147 (AUC 0.499) and is as good as the models, so among larger products the models add nothing over simple momentum in this run (ridge 1.167). Smaller bases give the largest model advantage (CatBoost 1.184 against rule 0.992 at US$30k). No significance tests; base features and fixed settings; origin-to-origin spread is large (see R5).
