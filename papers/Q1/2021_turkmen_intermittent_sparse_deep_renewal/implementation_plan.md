# Implementation plan: Turkmen, Januschowski, Wang, Cemgil (2021) - Deep renewal processes for intermittent and sparse series

**Access basis: PARTIAL FULL TEXT** (open access via PMC; first ~100,000 characters read by the collector). Model list and dataset results come from paper_info; training details beyond those (layer sizes, optimiser, covariates) are NOT in paper_info and are marked [FT].

## 1. Goal
Apply discrete-time renewal models (inter-demand time + demand size) with static, EWMA and RNN parameterisations to sparse EPB country x HS6 monthly series (new-market entries, lumpy lines), producing probabilistic forecasts, and compare against Croston-family baselines (SBA, TSB).

## 2. Data required and EPB mapping
- Series unit: (country_iso2, HS6) or (country_iso2, HS4) monthly US$ value; fiscal-month calendar (July = 1).
- Demand "events" = months with value > 0; inter-demand time = gap in months; demand size = US$ (or integer-scaled, see risk).
- Select sparse subset by ADI/CV2 classification; keep dense/smooth series out of this experiment (use other methods).
- Optional covariates: fiscal-month, age since first export, country/HS embeddings [FT whether paper used covariates].

## 3. Preprocessing specific to this method
1. De-cumulate to monthly; set negatives to 0 and flag.
2. Trim leading zeros before first export (series "birth") or treat as explicit zeros; document choice.
3. Compute ADI (mean inter-demand interval) and CV2 of non-zero sizes; label smooth/erratic/intermittent/lumpy (cut-offs 1.32 and 0.49).
4. Size discretisation: the paper uses count-type distributions (Poisson/NB/geometric). Convert US$ to counts (e.g., round(value/10,000)) or fit a continuous size distribution (lognormal/gamma) as an extension - mark as our deviation.
5. Pad/window series to fixed context + prediction length for RNN training (e.g., context 36, prediction 12).

## 4. Method steps
1. Implement baselines: seasonal-naive/zero forecast, Croston, SBA, TSB (statsforecast), static Poisson/NB.
2. Implement renewal likelihood: inter-demand time ~ geometric / NB, size ~ Poisson / NB (variants G-Po, G-NB, NB-Po, NB-NB from the paper).
3. Parameterisations: static (global params), EWMA (smoothed parameters), RNN (LSTM emitting distribution parameters at each step; trained with negative log-likelihood). In PyTorch (or GluonTS if available).
4. One global model across all sparse series, with optional learned series embeddings.
5. Forecast by sampling paths (e.g., 200-500) to obtain P50/P90 and expected totals over 3/6/12 months.
6. Hyperparameters: LSTM hidden size (32-128), layers (1-2), dropout, learning rate, context length, distribution family, EWMA smoothing, number of samples.
7. Optional: continuous-time variant is reported with no clear advantage - skip unless time allows.

## 5. Training/validation design
- Time split: train to FY(T-2), validation FY(T-1), test latest FY; rolling origins for stability.
- Metrics: quantile (pinball/weighted quantile) loss at P50 and P90 as in paper; CRPS approximation; MASE on point forecasts (aggregate to total over horizon, not per-month zeros); proportion of correctly predicted active months.
- Report by ADI/CV2 class.

## 6. Libraries
pandas, numpy, torch, gluonts (optional), statsforecast (Croston/SBA/TSB), scipy.stats, scikit-learn, properscoring.

## 7. Risks and limitations
- EPB sizes are continuous and large; count-based likelihoods need scaling that may distort results.
- Many HS6 lines new/disappearing due to HS revisions, creating false "births".
- Short history (~15 years) vs thousands of series; moderate sparsity but fewer series than M5.
- Paper showed classical SBA/TSB stayed competitive; expect modest gains.
- Fiscal seasonality in sparse data is weakly identifiable.

## 8. Effort and deliverables
- ~10-12 days: ADI/CV2 segmentation (1), baselines (2), renewal static/EWMA (2), RNN model (3), evaluation (2), buffer (2).
- Deliverables: segmentation table, renewal-model module, probabilistic accuracy table by segment, example forecast fan charts for new-market series.

## 9. Confirm in the full text
- Exact likelihoods and sampling procedure; training details (optimiser, epochs, network size, covariates).
- Evaluation protocol (train/test split, horizon) and metric definitions.
- How non-integer data were handled (if at all).
- Remaining datasets' results (only the first ~100k characters were read).
- Availability of the authors' code (GluonTS implementation).
