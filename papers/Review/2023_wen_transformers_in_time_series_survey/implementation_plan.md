# Implementation plan: Wen et al. (2023), Transformers in Time Series: A Survey (IJCAI)

**Basis: ABSTRACT/SUMMARY ONLY.** Known: taxonomy by network modifications and by application; empirical studies on robustness, model size, seasonal-trend decomposition. Individual model names and datasets are not in paper_info; flagged [FULL-TEXT].

## 1. Goal of using this item in our study
- Map the Transformer family into a justified, limited set of baselines for the EPB forecasting benchmark.
- Use its robustness and decomposition findings (to be confirmed) to design experiments on shock-prone export series.
- Cite for the claim that Transformer models need careful evaluation against simple baselines.

## 2. Data required & mapping to EPB fields
- Multivariate monthly panel: channels could be top-N countries or HS2 chapters (value USD, de-cumulated), plus target horizons.
- Static/dynamic covariates: fiscal month, year index, exchange rate (external, optional).
- Series count: choose a manageable channel set (e.g. top 20 countries, top 20 HS2 chapters) for multivariate Transformer variants.

## 3. Preprocessing specific to the method
- Transformers need long uniform windows: use context 24-36 months on about 190 monthly points, so expect few training windows; use stride 1.
- Per-series instance normalisation of log1p values (reversible); fill gaps explicitly; no zero-padding artefacts.
- Optionally apply seasonal-trend decomposition (STL, period 12) before modelling, to test the survey's decomposition point.
- Pool series into a global training set with series-id embeddings.

## 4. Implementation steps
1. Read the survey [FULL-TEXT]; build a table: model, key modification, complexity, reported strengths, caveats.
2. Choose 3 Transformer-family baselines from the table plus one simple linear baseline (e.g. DLinear-style) for fairness.
3. Implement via a library (see section 6) using one common data loader.
4. Run on country-level and HS2-level panels with the shared rolling-origin protocol.
5. Run ablations: with/without decomposition; reduced model size; input perturbations (noise, missing-month masks) to mimic the robustness analysis.
6. Compare with ETS/ARIMA/seasonal naive and GBM baselines.
7. Report whether added complexity helps on this short panel; document training cost.

## 5. Validation design
- Rolling-origin, last 2-3 FYs held out, horizons 1, 3, 6, 12 months.
- Metrics: MASE, RMSE (log), WAPE by level; seed variability (5 seeds, report mean and spread).
- Robustness checks: perturb COVID window, drop recent months.
- Report accuracy by country and HS chapter; compare against seasonal naive with DM test.

## 6. Libraries/tools
PyTorch; NeuralForecast or Time-Series-Library (open repository, confirm licence/availability), Darts; statsforecast; lightgbm; Optuna for tuning. (Tool names are ours, not from the survey.)

## 7. Risks & data limitations
- Roughly 190 monthly observations per series is tiny for Transformers; likely underperformance or high variance.
- Survey is generic; no trade or economic panel focus (per paper_info).
- Structural breaks and sparse HS series; instance normalisation can distort zero-heavy series.
- Compute cost and reproducibility across seeds.

## 8. Effort estimate & deliverables
- Reading and table: 1.5 days. Data loader and baselines: 2 days. Transformer runs and tuning: 5 days. Ablations/robustness: 2 days. Write-up: 1 day. Total about 11-12 days.
- Deliverables: model-mapping table, trained model configs, results by level, robustness figure, related-work text.

## 9. What to confirm in the full text
- The taxonomy structure and which models are recommended for forecasting.
- Details and conclusions of the robustness, model-size and decomposition studies.
- Datasets used there, and any remarks on short series or limited data.
- Whether later critiques (linear models beating Transformers) are acknowledged.
- Exact pages for citations.
