# Paper info

## Title
A Hybrid Approach to Multivariate Time Series Forecasting: Integrating VARIMA and Machine Learning Models

## Authors
Md Sohanur Rahman (RUET); Shumon Kumar Ray (SUST); Md. Mahadi Hasan (Ahsanullah University of Science and Technology); Shekh Rezwanul Ahmed (University of Dhaka)

## Year
2025

## Conference name & location
8th IEOM Bangladesh International Conference on Industrial Engineering and Operations Management, Dhaka, Bangladesh, 20-21 December 2025.

## Conference quality (CORE rank / indexing / publisher)
- CORE rank: unranked/unknown (not verified).
- Publisher: IEOM Society International; ISSN 2169-8767; ISBN 979-8-3507-4441-5.
- Scopus/IEEE indexing: Not accessed / not stated.
- Quality verified: NO.

## Paper type
Conference paper (methodological + applied).

## Link
[DOI 10.46254/BA08.20250079](https://doi.org/10.46254/BA08.20250079) | [IEOM index page](https://index.ieomsociety.org/index.cfm/item/58134)

## Access level
Abstract only.

## Abstract (paraphrased)
The authors propose a two-stage hybrid for multivariate series in the electronics sector. A VARIMA model first captures linear dependence and seasonality; machine-learning models are then fitted to its residuals to capture nonlinear structure. They report that the hybrid beats standalone models and suggest use in demand planning, promotion and policy.

## Methodology
Residual-learning hybrid: VARIMA, then ML on residuals; exogenous variables (year, month, promotions, weather, pricing, sales policies, Eid/festival effects).

## Models used (specific named models only)
VARIMA. The specific ML algorithms: Not accessed / not stated.

## Dataset
Real sales records from the electronics sector in Bangladesh; size and span: Not accessed / not stated.

## Results
Claimed superiority over standalone models; metrics: Not accessed / not stated.

## Research gap
Standalone linear or ML models miss either linear or nonlinear structure in multivariate demand series.

## Our possible contribution (Bangladesh country-wise HS export forecasting)
- Apply a VARIMA/VAR + ML-residual hybrid to multivariate panels of exports by destination country.
- Use cross-country co-movement (e.g. EU/US/UK) as the multivariate structure.
- Include calendar effects (Eid, fiscal-year, orders season) as exogenous variables.

## Novelty angles for our paper
- Hybrid linear + ML-residual forecasting for multi-destination export series, a combination not seen in Bangladesh export studies found here.
- Festival/seasonal covariates for export data.
- Comparison of hybrid vs direct multivariate DL.

## Future scope of the paper
Not stated in accessed text.

## How to apply it in our paper
- Fit VAR/VARIMA to top-destination monthly export vectors; model residuals with XGBoost/LSTM.
- Use as a baseline family beside univariate ARIMA.
- Cite as a recent Bangladeshi hybrid-forecasting reference (venue unranked).
