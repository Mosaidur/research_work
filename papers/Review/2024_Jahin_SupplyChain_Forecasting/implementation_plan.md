# Implementation plan: Jahin et al. (2024), Big Data-Supply Chain Management Framework for Forecasting

**Basis: ABSTRACT ONLY** (arXiv abstract page). Known: review/comparison of supply chain forecasting methods plus a framework (problem identification, data sourcing, exploratory analysis, model training, tuning, evaluation, optimisation), recommended KPIs/error metrics, feedback loop to refine preprocessing. Specific models and metrics are unseen; flagged [FULL-TEXT].

## 1. Goal of using this item in our study
- Use its workflow as the skeleton of our methodology section and repository pipeline.
- Take its recommended error metrics/KPIs as a starting set (after confirming) for model selection.
- Implement the feedback loop as periodic re-tuning when new EPB monthly releases arrive.

## 2. Data required & mapping to EPB fields
- Same EPB-derived panel: de-cumulated monthly USD value by country x HS level (HS2/HS4/HS6), plus aggregates.
- Framework stage "data sourcing" maps to: EPB report files (cumulative, Bengali period labels), plus optional external covariates (BDT/USD, partner GDP).
- Data-quality log fields: file id, FY, cutoff month, part number, negative-difference flags.

## 3. Preprocessing specific to the method
- Follow framework's preprocessing stage as an explicit checklist: missing values, outliers, scaling, encoding, feature selection [FULL-TEXT for the paper's specific techniques].
- Our concrete versions: month-name normalisation, de-cumulation, HS harmonisation, outlier flags (COVID FY2019-20 and 2024 disruption), log1p, lags/rolling means, fiscal-month dummies.
- Keep every transformation in versioned code with a data dictionary.

## 4. Implementation steps
1. Read the paper [FULL-TEXT]; transcribe the framework stages and metric recommendations into a one-page table.
2. Map each stage to a repo module (ingest, clean, EDA, features, train, tune, evaluate, monitor).
3. Run exploratory analysis notebook: seasonality, trend, intermittency per level; share of zeros by HS.
4. Train a model set (naive, ETS, ARIMA, GBM, one DL model) in a unified training script.
5. Tune with time-series CV (Optuna or grid) on training folds only.
6. Evaluate with the recommended metrics; select per-level winners.
7. Implement a re-tuning job: when a new month appears, re-ingest, re-run evaluation, log metric drift.
8. Document the workflow diagram in the paper methodology.

## 5. Validation design
- Rolling-origin expanding windows, last 2-3 FY holdouts, horizons 1, 3, 6, 12 months.
- Metrics: MAE, RMSE, MASE, WAPE, bias (signed error); add whichever KPIs the paper recommends after confirmation.
- Simulate the feedback loop retrospectively (monthly refits over holdout) and compare with static fit.
- Report by country and HS chapter.

## 6. Libraries/tools
pandas, pyarrow; statsmodels/statsforecast; scikit-learn; lightgbm; Optuna; MLflow or simple CSV logging for runs; pytest for pipeline tests; Graphviz for the workflow figure.

## 7. Risks & data limitations
- Paper is supply-chain/inventory oriented (inferred from abstract), not trade; metrics (e.g. service level) may not transfer.
- A generic framework gives limited novelty; value is structure and citation.
- Abstract-only: do not attribute specific techniques until verified.
- Retraining loop adds compute and complexity for modest gain in annual-scale research.

## 8. Effort estimate & deliverables
- Reading and mapping: 1 day. EDA: 1.5 days. Unified training script: 2 days. Tuning/evaluation: 2 days. Retraining simulation: 1.5 days. Documentation: 1 day. Total about 9 days.
- Deliverables: stage-to-module table, pipeline repository structure, metrics table, retraining simulation results, methodology figure.

## 9. What to confirm in the full text
- Exact stage names and the recommended KPIs/error metrics.
- Models compared in the review and any evidence on which work best.
- Preprocessing techniques discussed (imputation, outliers, feature selection).
- Description of the feedback loop.
- Journal quartile and final published version differences from arXiv.
