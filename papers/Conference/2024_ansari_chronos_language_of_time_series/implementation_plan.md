# Implementation plan: Chronos (Ansari et al., 2024) on EPB exports

**Access basis: ABSTRACT ONLY (arXiv preprint, venue unverified).** Known: scaling + quantization tokenization, T5-family models 20M-710M, cross-entropy training, synthetic data (KernelSynth/TSMix per search summary), probabilistic forecasts, 42-dataset benchmark, univariate/no covariates. Checkpoint names, context lengths and sampling settings are marked [CONFIRM].

## 1. Goal
Establish a probabilistic zero-shot baseline for monthly export series, then test light fine-tuning, and compare with ETS/ARIMA/ML/PatchTST/TimesFM. Question: does a general pretrained model beat seasonal naive/ETS on short, shock-prone EPB series?

## 2. Data required and EPB mapping
- Target `value_usd` monthly (de-cumulated), index = `fiscal_year/fiscal_month` mapped to a calendar month-end timestamp.
- Series: total; country totals (top 30-50); HS2 totals; country x HS2 (top few hundred); a sample of HS4/HS6 for the sparse-series stress test.
- Covariates: none used by Chronos (univariate); USD/BDT or partner indicators are only possible via a residual/stacked second stage.

## 3. Preprocessing specific to this method
1. De-cumulate, fix negative values (clip at 0, flag), regular monthly grid; do NOT log-transform by default (Chronos applies mean scaling internally, [CONFIRM]); test log1p as a variant.
2. Drop leading zeros before the first export; keep interior zeros (the quantizer handles them but they cause flat forecasts).
3. Context length: use all available history up to the model maximum (e.g. 512 [CONFIRM]); the series are ~190 points so full history fits.
4. Format as lists of tensors / a GluonTS-style dataset; horizon H in {3, 6, 12}.

## 4. Method implementation steps
1. Zero-shot: load pretrained Chronos checkpoints (tiny, mini, small, base, large; [CONFIRM] exact names) via the `chronos-forecasting` package; draw 20-100 sample paths; use median as point forecast and 10/90 quantiles as intervals.
2. Run all series on a rolling-origin schedule with no training on EPB data.
3. Model-size study: tiny vs small vs large to see if size helps on short series.
4. Fine-tuning plan: continue training the small/mini checkpoint on EPB training windows only (all series pooled), lr ~1e-5 to 1e-4, few thousand steps, early stopping on a validation FY; compare zero-shot vs fine-tuned. Hyperparameters [CONFIRM] against the authors' recipe.
5. Optional covariate extension: fit LightGBM on Chronos residuals with USD/BDT, calendar, and agreement dummies.
6. Optional hierarchical step: reconcile forecasts (bottom-up / MinT) using sample paths for coherent country -> HS2 -> total.
7. Baselines: naive, seasonal naive, ETS, SARIMA (AutoARIMA), LightGBM global, PatchTST, TimesFM zero-shot.

## 5. Validation design
- Rolling-origin by FY: origins at end of FY2019-20 (pre-test), FY2020-21, FY2021-22, FY2022-23, FY2023-24; horizon up to 12 months. Fine-tuning data stops at each origin.
- Point metrics: MASE, sMAPE (zero-guarded), WAPE, RMSE. Probabilistic: weighted quantile loss / CRPS approximation, 80% interval coverage.
- Stratify by series size, intermittency, and shock windows (COVID, Jul-Aug 2024); Diebold-Mariano vs seasonal naive.

## 6. Libraries/tools
Python, PyTorch, `chronos-forecasting` (Hugging Face weights), `transformers`, `peft` optional, `gluonts`, `statsforecast`, LightGBM, `hierarchicalforecast`.

## 7. Risks and limitations
- Pretraining corpus is not trade-focused; possible leakage if public data in the corpus overlap (unlikely for EPB, but check [CONFIRM]).
- Quantization to a fixed vocabulary struggles with heavy-tailed or zero-inflated sparse HS series.
- Univariate only; policy/exchange-rate effects ignored; structural breaks may produce overconfident intervals.
- GPU needed for large models and fine-tuning.

## 8. Effort estimate and deliverables
~6-8 days: zero-shot pipeline 2, rolling evaluation 2, fine-tuning 2, baselines/analysis/write-up 2.
Deliverables: inference/fine-tune scripts, forecast parquet with quantiles, metric tables, calibration plot.

## 9. Confirm in the full text
- Checkpoint sizes, context/prediction lengths, tokenizer bins and scaling rule.
- Benchmark I (in-domain) vs II (zero-shot) definitions and which baselines were used.
- Fine-tuning protocol (steps, lr) and reported gains; sampling settings used for point forecasts.
- Augmentation details (TSMix, KernelSynth) and whether any monthly economic data are in the corpus.
