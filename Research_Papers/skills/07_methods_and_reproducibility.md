# 07 Methods and Reproducibility

**Use when:** writing the data and methods sections, or preparing code and data for release.

## Write the methods so that another researcher gets the same numbers

| Element | What to state |
|---|---|
| Data | Source, access date, file inventory, coverage, unit and currency, classification and edition, known gaps |
| Cleaning | Each rule in order with the count of records affected |
| Panel construction | Unit of analysis, time index (fiscal year definition), handling of partial years and missing years |
| Label | Formula, thresholds, minimum base, consistency rule, and the sensitivity grid |
| Features | Definition, information window (only data available at the origin), transformations |
| Models | Family, library and version, hyperparameter search space, tuning procedure, seed |
| Validation | Expanding-window origins, gap between train and label window, nested tuning if used |
| Baselines | Naive persistence, drift, linear/logistic, ETS, ARIMA, with their settings |
| Metrics | Regression, classification and ranking metrics with formulas and why chosen |
| Tests | Which comparisons use which test, with multiple-comparison handling |
| Explanation | Method (for example SHAP) and which model it is applied to |

## Leakage checklist

- Features use only data up to the origin; check rolling windows and normalisation are fitted on the training period only.
- Labels at origin t use periods after t; no overlap with the features.
- Product-level splits by time, not random rows.
- Hyperparameters are tuned inside the training window.
- Any threshold is fixed before looking at test performance, or the sensitivity grid is reported in full.

## Reproducibility package

- Folder layout (raw, interim, processed, configs, notebooks or scripts, outputs, docs).
- Environment file with pinned versions and a random-seed policy.
- One command or notebook order that regenerates every table and figure.
- Data dictionary and a changelog of cleaning decisions.
- Statement of what cannot be released (licence, size) and how to obtain it.

## Writing style

Use the past tense for what was done, the present tense for what the method is. Put long parameter lists in an appendix table.
