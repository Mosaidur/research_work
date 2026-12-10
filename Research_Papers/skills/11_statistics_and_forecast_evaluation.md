# 11 Statistics and Forecast Evaluation

**Use when:** designing validation, choosing metrics, comparing models or explaining predictions.

## Validation design for short panels

- Use expanding-window (rolling-origin) evaluation: for each origin t, train on information up to t, predict the label built from t+1..t+h.
- With overlapping horizons, leave a gap so label windows do not leak into training features.
- Report results per origin as well as the average; with few origins, show them all.
- Tune hyperparameters only inside the training window (nested or inner time-ordered folds). Random k-fold is not acceptable for temporal targets.

## Baselines and conventional comparators (always include)

Use a ladder from simple to complex and evaluate every rung on identical folds and metrics:

1. Rule-based: last value, historical mean, drift, trailing-growth rank rule.
2. Classical time series: exponential smoothing family, ETS, ARIMA, Theta, and an average of them.
3. Econometric: pooled autoregression, fixed-effects regression, logit or probit.
4. Regularised linear: Ridge, Lasso, Elastic Net.
5. Other machine learning: single tree, k-nearest neighbours, SVM, small neural network.

Tune each rung with the same budget. Report coverage (which products each method can handle), results on the common set, and the gain of each rung over the one below it. A complex model that does not beat the simpler rungs has not earned a place, and saying so is a valid finding.

## Metrics

| Task | Metrics | Note |
|---|---|---|
| Regression of growth | MAE, RMSE, MASE, rank correlation (Spearman) | Prefer scale-free metrics; winsorise extreme growth |
| Classification | Precision, recall, F1, PR-AUC, ROC-AUC, Brier score, calibration plot | Class imbalance: PR-AUC and precision at K matter more than accuracy |
| Ranking | Precision@K, Recall@K, NDCG@K, mean average precision | Matches the policy use: a short list |

## Tests and uncertainty

- Compare forecasts with the Diebold-Mariano test, with the small-sample correction (Harvey-Leybourne-Newbold); remember it compares forecast sequences, not models in general.
- Use bootstrap confidence intervals (block bootstrap over time, cluster by product or chapter where relevant).
- With many comparisons, control the false-discovery rate or present a model confidence set; do not scan for the single significant pair.
- Report seeds: mean and spread over at least 5 seeds for stochastic learners.

## Explanation

- SHAP (TreeSHAP) on the final tree model: global importance, dependence plots, a few product-level examples.
- Check stability: do the top features persist across origins and seeds?
- Describe attributions as properties of the model, not causes in the economy.

## Small-base and heavy-tail problems

- Apply a minimum base value for labels, log or Winsorised transforms for regressions, and show results with and without the filter.
- Report how many products each filter removes.

## Output

A table of metrics by model and origin, a significance table, a calibration figure, a SHAP figure, and an appendix with the sensitivity grid.
