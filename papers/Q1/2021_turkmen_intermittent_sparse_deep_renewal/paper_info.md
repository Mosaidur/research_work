# Forecasting intermittent and sparse time series: A unified probabilistic framework via deep renewal processes

## Title
Forecasting intermittent and sparse time series: A unified probabilistic framework via deep renewal processes

## Authors
Ali Caner Turkmen; Tim Januschowski; Yuyang Wang; Ali Taylan Cemgil

## Year
2021

## Journal/Venue
PLOS ONE, 16(11): e0259764

## Journal type & category
Peer-reviewed open-access journal; multidisciplinary; Public Library of Science. Quartile: Q1 (claimed; verify on Scimago)

## Paper type
Methodological + empirical forecasting study

## Link
[DOI 10.1371/journal.pone.0259764 (PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC8629246/)](https://doi.org/10.1371/journal.pone.0259764)

## Access level
Open access; first ~100,000 characters of full text read via PMC

## Abstract (paraphrased)
The paper builds a probabilistic framework for intermittent demand based on discrete-time renewal processes, generalising Croston-type models. Exponential smoothing is replaced by recurrent networks (LSTM), and a continuous-time point-process variant is also covered. Models are tested on synthetic and real intermittent datasets.

## Methodology
Renewal-process decomposition of demand into inter-demand times and demand sizes with flexible distributions (Poisson, negative binomial, geometric, exponential), with static, EWMA or RNN parameterisations; evaluated with probabilistic loss.

## Models used
Static G-Po, Static G-NB, EWMA G-Po/G-NB, NB-Po, NB-NB (static, EWMA, RNN), continuous-time E-Po/E-NB; SBA and TSB as classical comparators.

## Dataset
Car Parts (2,503 monthly series), Auto (1,227), RAF (5,000), UCI online retail (1,381 daily), M5 Walmart (30,490); synthetic periodic, alternating and random demand.

## Results
RNN models improved P50 loss by about 10% and P90 by over 5% versus the static Croston-like baseline, on par or better on four of five datasets (Auto the exception); classical SBA and TSB stayed competitive; continuous-time showed no clear advantage.

## Research gap
Unified probabilistic treatment of intermittent/sparse demand beyond point forecasts.

## Our possible contribution
- Apply to sparse HS6 x country series in EPB data
- Provide probabilistic forecasts for lumpy new-market exports

## Novelty angles for our paper
- Intermittent-demand methods applied to export (not retail/spare-parts) series
- Treating market entry/exit events as renewal processes
- Segmenting series by ADI/CV2 before choosing model

## Future scope of the paper
Not accessed / not stated (not extracted from the portion read).

## How to apply it in our paper
- Classify series by ADI and CV2 (smooth/erratic/intermittent/lumpy)
- Use Croston/SBA/TSB as baselines for sparse series, deep renewal for comparison
- Evaluate with quantile losses
