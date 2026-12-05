# Implementation plan: TimesFM (Das et al., ICML 2024) on EPB exports

**Access basis: ABSTRACT/PROCEEDINGS PAGE ONLY.** Known: patch-as-token decoder-only transformer, large real+synthetic pretraining, zero-shot forecasting across horizons/granularities; ~200M parameters and ~100B points come from a Google blog, not the paper. Patch lengths, context limits, frequency flags, covariate support and evaluation sets are marked [CONFIRM].

## 1. Goal
Benchmark a zero-shot foundation model against ARIMA/ETS/ML/DL on Bangladesh monthly export series, and test light fine-tuning and covariate-aware use. Answer whether pretraining on non-trade data transfers to short, shock-prone EPB series.

## 2. Data required and EPB mapping
- Target: de-cumulated monthly `value_usd`; timestamp from `fiscal_year/fiscal_month` (Jul = month 1 of FY) converted to calendar month.
- Series set: total; country totals (top 30-50); HS2 totals; country x HS2 pairs (top ~200-300); small sample of HS4/HS6 sparse lines.
- Covariates: USD/BDT, partner demand proxies, Eid/festival flags (only if the released TimesFM version supports covariates, e.g. via in-context regression; [CONFIRM]).

## 3. Preprocessing specific to this method
1. De-cumulate; handle negatives (clip, flag); regular monthly grid from Jul 2010.
2. Pass raw or log1p-scaled values (test both; internal normalisation behaviour [CONFIRM]).
3. Set frequency indicator to the monthly category in the API (the paper describes granularity handling; exact flag [CONFIRM]).
4. Context: full available history (the series are ~190 points), padded/truncated to the model's context multiple of the patch length; horizon H in {3, 6, 12}.
5. Remove leading zeros; keep interior zeros; mark all-zero windows as unforecastable and fall back to naive.

## 4. Method implementation steps
1. Zero-shot: load the public TimesFM checkpoint (200M-class; version [CONFIRM]) via the `timesfm` package; forecast each series at each rolling origin; use the point forecast and, if available, the quantile heads.
2. Batch all series for efficient inference; fix seed (decoding is deterministic for point forecast).
3. Comparison grid: seasonal naive, ETS, AutoARIMA, LightGBM global (lags + calendar), PatchTST, Chronos zero-shot.
4. Fine-tuning plan (stage 2): continue training on EPB training windows with a small lr (~1e-5), freeze lower layers or use LoRA, a few epochs, early stopping on validation FY. Done only if the package/checkpoint supports it; otherwise reimplement or report as future work.
5. Covariate stage: if supported, add USD/BDT and calendar; else fit a residual-correction LightGBM on TimesFM errors using these covariates.
6. Optionally reconcile country -> HS2 -> total forecasts with MinT/bottom-up.
7. Ablation: context length (24, 48, 96, full) to test sensitivity.

## 5. Validation design
- Rolling-origin by fiscal year; origins at FY2019-20 end, FY2020-21, FY2021-22, FY2022-23, FY2023-24; evaluate horizons 1-12.
- Metrics: MASE (m=12), sMAPE/WAPE, RMSE; scaled quantile loss if quantiles are used.
- Segment by series size, intermittency, shock periods (COVID, Jul-Aug 2024); Diebold-Mariano vs seasonal naive and vs ETS.

## 6. Libraries/tools
Python, `timesfm` (JAX or PyTorch build), PyTorch, `statsforecast`, LightGBM, `hierarchicalforecast`, pandas; GPU recommended but CPU inference is feasible for a few thousand short series.

## 7. Risks and limitations
- Pretraining skew toward Google Trends/Wikipedia (per the blog) may mismatch export dynamics; no trade-specific validation in the abstract.
- Short history and abrupt regime changes; zero-inflated HS series.
- Model/API versions change; results depend on the checkpoint, so record the exact version.
- Fine-tuning and covariate support may not be available in the open release.

## 8. Effort estimate and deliverables
~5-8 days: inference pipeline 2, rolling evaluation 2, covariate/fine-tune variant 2, analysis/write-up 2.
Deliverables: inference scripts, forecast tables, metric comparison vs baselines, context-length ablation, written limitations.

## 9. Confirm in the full text
- Patch lengths (input/output), maximum context, frequency handling, model size.
- Pretraining corpus composition and the zero-shot benchmark sets (e.g. Monash, ETT) and baselines.
- Whether covariates/fine-tuning are in the paper or only in later releases.
- Any guidance on short series, intermittent series, or scaling/normalisation.
