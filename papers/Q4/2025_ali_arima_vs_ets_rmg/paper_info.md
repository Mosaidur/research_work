# Paper information

## Title
ARIMA vs. ETS for RMG Export Forecasting of Bangladesh: A Comparative Study on Model Accuracy

## Authors
Md Polash Ali, Asma Zaman Sadia, Murshida Khanam

## Year
2025

## Journal/Venue
Dhaka University Journal of Science, vol. 73(2), pp. 101-105

## Journal type & category
University journal hosted on BanglaJOL; likely unindexed in Scimago or Q4 (not verified).

## Paper type
Comparative forecasting article

## Link
[10.3329/dujs.v73i2.82767](https://doi.org/10.3329/dujs.v73i2.82767) (https://banglajol.info/index.php/DUJS/article/view/82767)

## Access level
Abstract only (BanglaJOL)

## Abstract (paraphrased)
The study compares ARIMA and ETS for forecasting annual RMG exports and finds ETS more accurate, projecting continued growth for 2024-2028. Training used 1983-2015 and testing 2016-2023; MAPE was 8.47% for ETS versus 19.74% for ARIMA, and the Diebold-Mariano test favoured ETS at the 15% level.

## Methodology
Log transform, auto.arima and ets in R, hold-out evaluation, MAPE/RMSE, Diebold-Mariano.

## Models used
ARIMA(2,2,0); ETS(A,Ad,N)

## Dataset
Annual RMG exports 1983-2023 from BGMEA

## Results
ETS: MAPE 8.47%, RMSE 3794.72; ARIMA: 19.74% and 8334.12.

## Research gap
Annual data only, no ML, no exogenous variables, aggregate RMG.

## Our possible contribution
- Baseline for statistical models.
- Their hybrid/ML suggestion fits our plan.

## Novelty angles for our paper
- Monthly, country-wise and HS-level.
- ML/DL comparison.

## Future scope of the paper
Hybrid or ML models with external factors.

## How to apply it in our paper
- Use ETS/ARIMA baselines.
- Use the DM test.
