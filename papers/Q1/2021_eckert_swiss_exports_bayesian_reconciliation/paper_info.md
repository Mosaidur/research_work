# Forecasting Swiss exports using Bayesian forecast reconciliation

## Title
Forecasting Swiss exports using Bayesian forecast reconciliation

## Authors
Florian Eckert; Rob J. Hyndman; Anastasios Panagiotelis

## Year
2021

## Journal/Venue
European Journal of Operational Research, vol. 291(2), pp. 693-710 (earlier versions: Monash EBS Working Paper 14/19; KOF Working Paper 19-457)

## Journal type & category
Peer-reviewed journal; Operations research / forecasting; Elsevier. Quartile: Q1 (claimed; verify on Scimago)

## Paper type
Empirical forecasting study with methodological contribution

## Link
[EconPapers record (working-paper version, lists journal article)](https://econpapers.repec.org/RePEc:msh:ebswps:2019-14)

## Access level
Abstract-level only (working-paper abstract and RePEc journal citation); full text not accessed

## Abstract (paraphrased)
The paper forecasts 13,118 series of Swiss goods exports that are grouped hierarchically by export destination and product category. It compares existing forecast-reconciliation methods with a new Bayesian reconciliation framework that allows explicit estimation of reconciliation biases, incorporation of prior judgement, and exclusion of negative reconciled forecasts. The authors conclude that reconciliation delivers coherent forecasts and also improves accuracy.

## Methodology
Base forecasts at every node of a destination x product hierarchy are reconciled so they add up; a Bayesian formulation extends the standard (e.g., MinT-type) reconciliation approach. Detailed estimation steps not accessed.

## Models used
Bayesian forecast reconciliation; existing reconciliation methods (specific base models and named reconciliation variants not accessed).

## Dataset
13,118 time series of Swiss goods exports, grouped by destination and product category (frequency and period not accessed).

## Results
Reconciliation improves forecast accuracy as well as coherence (per abstract). Quantitative results not accessed.

## Research gap
Abstract-level: need for coherent, accurate forecasts across very large export hierarchies; handling of biases and non-negativity in reconciliation.

## Our possible contribution
- Apply destination x HS-product reconciliation to Bangladesh EPB exports, a developing-country, garment-dominated case
- Test non-negative reconciliation on sparse low-value HS lines
- Compare reconciliation with direct ML models

## Novelty angles for our paper
- First (to our knowledge within this collection) hierarchical reconciliation on Bangladesh country x HS data
- Reconciliation under heavy concentration (RMG share) and many zero series
- Combining reconciliation with LDC-graduation scenario adjustments

## Future scope of the paper
Not accessed / not stated (full text not read).

## How to apply it in our paper
- Build hierarchy: total > HS section > HS chapter > HS6 and total > region > country, plus the cross-grouped structure
- Use Bayesian/MinT-style reconciliation as post-processing for ETS/ARIMA/ML base forecasts
- Evaluate accuracy at each level with MASE/RMSSE using rolling origin on FY2010-2026
