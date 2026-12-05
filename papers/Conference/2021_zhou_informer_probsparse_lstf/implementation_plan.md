# Implementation plan: Informer (Zhou et al., AAAI-21) on EPB exports

**Access basis: ABSTRACT/METADATA ONLY.** Architecture details below (ProbSparse attention, distilling, generative decoder) come from the abstract; hyperparameters, baselines and dataset names are not in paper_info.md and are marked [CONFIRM].

## 1. Goal
Use Informer as a long-horizon deep baseline for monthly Bangladesh export series (country and HS aggregates), testing whether sparse-attention Transformers help on a short (~190 months), shock-prone panel versus seasonal naive / ETS / ARIMA. Report accuracy by country and HS chapter.

## 2. Data required and EPB mapping
- Target: `value_usd` de-cumulated monthly, keyed by `fiscal_year, fiscal_month (Jul=1..Jun=12)`.
- Series units: (a) total exports; (b) country_iso2 totals (top ~20 destinations); (c) HS2 chapter totals (top ~15, e.g. 61, 62, 63, 03, 64); (d) optional country x HS2 for top pairs. HS4/HS6 too sparse for this model.
- Covariates (Informer takes time-stamp features and multivariate inputs): fiscal-month, calendar month, Eid/festival flag; optional USD/BDT, partner GDP (external, not in EPB).

## 3. Preprocessing specific to this method
1. De-cumulate Jul-Mar style reports into monthly values; fix negatives from revisions (clip or reallocate).
2. Build a regular monthly grid Jul 2010 to latest month; no gaps allowed, so interpolate/flag missing months.
3. log1p transform, then per-series standardisation using train-window statistics only.
4. Encode time features (month-of-year, fiscal-month, year index) as Informer's timestamp embedding.
5. Windowing: look-back L (e.g. 24-36), label length (e.g. 12), horizon H in {6, 12} months. Short history means few windows; consider stride 1.
6. Multivariate mode: stack ~10-20 related series as channels (M mode) vs univariate (S mode).

## 4. Method implementation steps
1. Clone the official Informer implementation (repo named in paper_info); write a custom Dataset class reading `export_long.parquet`.
2. Configure encoder with ProbSparse attention + distilling, generative decoder emitting H steps in one pass.
3. Start small because data are tiny: d_model 64-128, 2 encoder layers, 1 decoder layer, heads 4, dropout 0.1-0.3, sampling factor c=5 (default, [CONFIRM]), Adam lr 1e-4, early stopping on a validation FY.
4. Train one global model over all selected series (series id as channel or as sample) vs per-series models; compare.
5. Ablate: ProbSparse vs full attention; distilling on/off (supports the paper's claims on our data).
6. Baselines: naive, seasonal naive (lag 12), ETS, SARIMA, plus a DLinear/linear baseline (the paper_info future-scope note says attention may not beat linear models on short data), and PatchTST for comparison.
7. Seeds: >=5 per config; report mean and std.
8. Output: point forecasts for H months, back-transformed with expm1; no probabilistic output (Informer is point-forecast).

## 5. Validation design
- Rolling-origin with FY holdouts: train through FY2020-21, validate FY2021-22; test FY2022-23 to latest (last 2-3 fiscal years), refitting or at least re-windowing each origin.
- Metrics: MASE (seasonal, m=12), sMAPE, WAPE, RMSE on original US$ scale; MAE/MSE on normalised scale for comparability with the paper.
- Significance: Diebold-Mariano versus seasonal naive; breakdown by series size and by COVID/2024-unrest periods.

## 6. Libraries/tools
Python, PyTorch, official Informer code (or Time-Series-Library), pandas, statsmodels, statsforecast (baselines), sktime/Darts optional, Optuna for small searches.

## 7. Risks and limitations
- ~190 monthly points per series is far shorter than the paper's LSTF datasets (likely high-frequency; [CONFIRM]); overfitting risk is high, and long input windows consume most of the history.
- Cumulative-release de-cumulation noise propagates into targets.
- Structural breaks (COVID, 2024 unrest, LDC graduation) violate stationarity.
- Sparse HS series (zeros) are unsuitable for log/scale normalisation.
- Informer is point-only; no calibrated uncertainty.

## 8. Effort estimate and deliverables
~8-10 days after the cleaned panel exists: adapter/data loader 2, training + tuning 3, baselines 2, ablations/analysis 2, write-up 1.
Deliverables: `informer_export.py`, config files, result tables (per country/HS), ablation table, forecast plots, short methods text.

## 9. Confirm in the full text
- Exact ProbSparse sampling factor, distilling layers, encoder/decoder sizes, input/label lengths used.
- The four datasets, their frequency and length; baselines compared; metrics (MSE/MAE).
- Whether univariate and multivariate settings used different hyperparameters.
- Any guidance on short-sequence behaviour or minimum data length; training details (epochs, batch size, loss).
