# Paper info

## Title
A novel machine learning approach to predict the export price of seafood products based on competitive information: The case of the export of Vietnamese shrimp to the US market

## Authors
Nguyen Minh Khiem, Yuki Takahashi, Hiroki Yasuma, Khuu Thi Phuong Dong, Tran Ngoc Hai, Nobuo Kimura

## Year
2022 (published 29 Sep 2022; vol. 17, issue 9, e0275290)

## Journal/Venue
PLoS ONE

## Journal type & category
Q1 (claimed; verify on Scimago). Multidisciplinary open-access journal (PLOS). Quartile not verified.

## Paper type
Research article (applied ML forecasting)

## Link
[https://doi.org/10.1371/journal.pone.0275290](https://doi.org/10.1371/journal.pone.0275290)

## Access level
Full text read (PMC version; first ~100k characters of ~153k).

## Abstract (paraphrased)
The study predicts the monthly export price of Vietnamese shrimp to the US using information about six competing exporters. A super learner combining 10 ML algorithms is evaluated at 3, 6, 9 and 12-month horizons and interpreted with SHAP. It beats every single algorithm. Competitor prices (India, Thailand, China), WTO membership and the EMS shrimp disease were the most influential drivers.

## Methodology
Super learner (stacked ensemble with forward selection of base learners and an extra-trees meta-learner); multi-horizon forecasting; SHAP interpretation; scikit-learn implementation.

## Models used
Linear regression, lasso, ridge, elastic net, k-NN, SVR, decision tree, random forest, gradient boosting, MLP (base); extra trees (meta-learner); SHAP.

## Dataset
Monthly data May 1995-May 2019 from USDA, WTO and FAO; 7 leading US frozen shrimp exporters (Vietnam plus 6 competitors); 13 predictors; 75/25 train-test split (test May 2013-May 2019).

## Results
Super learner MAPE 0.80% (3 mo), 1.19% (6 mo), 1.06% (9 mo), 1.12% (12 mo). Best single model lasso 5.46-5.92%; neural network worst (10.04% at 3 months to 22.81% at 12 months). India price gap was the most influential feature. The paper has a few internal inconsistencies between table and text for linear regression MAPE.

## Research gap
Existing price forecasts ignore competitor information; (for us) it is price-level, single product, single destination.

## Our possible contribution
- Add competitor-country information (India, Vietnam, China, Pakistan, Cambodia export prices/values to the same destination) for Bangladesh RMG HS codes.
- Apply stacked ensembles at multiple horizons to country-HS values.

## Novelty angles for our paper
- Competitor-aware forecasting for Bangladesh in key markets (US, EU, UK) using Comtrade mirror data.
- Many products and destinations, not one product-destination pair.
- Use time-ordered rolling validation instead of a single split.
- Treat tariff/LDC-graduation events as policy variables similar to their WTO/anti-dumping variables.

## Future scope of the paper
Not stated in the text I saw; limitations inferred: single train/test split, manual hyperparameters, small feature set.

## How to apply it in our paper
- Reuse the super-learner template (lasso/RF/GBM base, extra-trees meta) as an ML benchmark.
- Build competitor-gap features and use SHAP to quantify competitor influence.
- Report errors at 3/6/9/12-month horizons.
