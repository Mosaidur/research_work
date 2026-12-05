# Implementation plan: PatchTST (Nie et al., ICLR 2023) on EPB exports

**Access basis: ABSTRACT ONLY.** Known from the abstract: patching of subseries as tokens, channel-independence with shared weights, supervised and masked self-supervised pretraining, transfer. Datasets, baselines, patch length/stride, model sizes are not in paper_info.md and are marked [CONFIRM].

## 1. Goal
Apply a channel-independent, shared-weight patch Transformer across many country and HS export series (global model), and test the paper's pretrain-then-fine-tune idea: pretrain on all countries/HS codes, fine-tune on sparse ones. Compare against classical baselines and other foundation/DL models.

## 2. Data required and EPB mapping
- Target: monthly `value_usd` by `fiscal_year, fiscal_month`, de-cumulated from EPB cumulative reports.
- Channels (each treated independently): total; country_iso2 totals (top 30-50); HS2 totals (top ~20-30); country x HS2 (top few hundred by value); HS4 for large lines if length permits.
- Optional covariates are NOT natively supported in channel-independent PatchTST; add as extra channels only as an ablation (USD/BDT, partner GDP).

## 3. Preprocessing specific to this method
1. De-cumulate, repair negatives, regular monthly grid from Jul 2010.
2. log1p, then per-series instance normalisation (RevIN-style, [CONFIRM] exact form) computed on the look-back window.
3. Filter series with fewer than ~60 non-zero months or >50% zeros for the main run; keep them for a separate sparse-series experiment (fine-tune/transfer).
4. Look-back L chosen so patching is meaningful: L = 36 or 48 months, patch length 6 or 12, stride 3 or 6 (with padding at end); horizon H in {3, 6, 12}.
5. Pretraining set: all training-period windows across all channels; mask ratio ~40% for self-supervised ([CONFIRM] value).

## 4. Method implementation steps
1. Obtain official PatchTST code (or NeuralForecast/HF implementation) and write a loader that samples windows from all series, with series id for bookkeeping only.
2. Supervised baseline: small PatchTST (d_model 64-128, 2-3 layers, 4 heads, dropout 0.2-0.3) trained jointly over all channels with MSE loss.
3. Self-supervised variant: masked patch reconstruction pretraining on all series, then (a) linear-probe head only, (b) full fine-tuning on H-step forecasting.
4. Transfer experiment: pretrain on dense series (RMG chapters, big countries), fine-tune on sparse HS/country series; compare against training from scratch.
5. Ablate: channel-independent vs channel-mixing (single series stacked), patching on/off, L in {24, 36, 48}.
6. Baselines: naive, seasonal naive, ETS, SARIMA, LightGBM global model, DLinear, Informer, Chronos/TimesFM zero-shot.
7. Multiple seeds (>=5); early stopping on validation FY.

## 5. Validation design
- Rolling-origin by fiscal year: train to FY2019-20 (or FY2020-21), validate next FY, test last 2-3 FYs; repeat with 2-3 origins.
- Metrics: MASE (m=12), sMAPE with zero guard, WAPE aggregated across series, RMSE in US$; report per-segment (large vs sparse series, RMG vs non-RMG, pre/post shock).
- Diebold-Mariano against seasonal naive; paired comparison scratch vs pretrained.

## 6. Libraries/tools
PyTorch, official PatchTST repo or `neuralforecast`/HF Transformers, pandas/pyarrow, statsforecast, LightGBM, Optuna, matplotlib.

## 7. Risks and limitations
- Very short history (~190 months) gives few patches and few training windows; long look-backs favoured in the paper may be infeasible.
- Channel independence ignores cross-country/product linkages (e.g. EU-wide shocks).
- De-cumulation errors; zero-heavy HS series break normalisation.
- Self-supervised gains may not transfer to heterogeneous trade series; pretrained weights from other domains are not directly usable.
- Point forecasts only.

## 8. Effort estimate and deliverables
~9-11 days: data adapter 2, supervised model + tuning 3, pretraining/transfer experiments 3, baselines/analysis 2, write-up 1.
Deliverables: training scripts, config, per-segment result tables, scratch-vs-pretrained comparison, forecast plots.

## 9. Confirm in the full text
- Patch length, stride, look-back lengths and model sizes used; mask ratio and pretraining epochs.
- Datasets and their frequencies; baselines; whether instance normalisation is used and how.
- Exact claims on transfer (which source and target datasets).
- Whether the method supports covariates or only past values; the loss function; hyperparameter search ranges.
