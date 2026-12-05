# Paper info

## Title
Product progression: a machine learning approach to forecasting industrial upgrading

## Authors
Giambattista Albora, Luciano Pietronero, Andrea Tacchella, Andrea Zaccaria

## Year
2023

## Journal/Venue
Scientific Reports (Nature Portfolio)

## Journal type & category
Q1 (claimed; verify on Scimago). Multidisciplinary open-access journal. Quartile not verified.

## Paper type
Research article (methodology/benchmark)

## Link
[https://doi.org/10.1038/s41598-023-28179-x](https://doi.org/10.1038/s41598-023-28179-x)

## Access level
Abstract only (Crossref abstract and search snippets); full text not read.

## Abstract (paraphrased)
The paper argues that economic-complexity relatedness measures should be judged by out-of-sample forecasting. It benchmarks several ML models on predicting which products a country will start exporting competitively. Tree-based algorithms performed best, beating a strong autocorrelation baseline and other supervised methods. The best setup excluded the target country from training during cross-validation, which gives policy-usable feasibility estimates for new products.

## Methodology
Country-product export matrices (Revealed Comparative Advantage activation) as prediction target; supervised ML with country-held-out cross-validation; comparison with relatedness and autocorrelation baselines.

## Models used
Tree-based ensembles (Random Forest, XGBoost per related search snippets); other supervised models and relatedness baselines (full list Not accessed / not stated).

## Dataset
Country-product export data at product level (specific database, HS level, and years Not accessed / not stated in the abstract I saw).

## Results
Tree-based models gave the best forecasts of new product activation; numeric scores Not accessed / not stated.

## Research gap
Complexity/relatedness measures lacked systematic out-of-sample evaluation.

## Our possible contribution
- Predict which HS products Bangladesh could newly export (beyond RMG) using EPB HS-level data.
- Combine feasibility (relatedness) forecasts with value forecasts.
- Quantify diversification potential by destination.

## Novelty angles for our paper
- Use EPB national data (finer than Comtrade mirror) for a single country, with destination dimension.
- Combine activation prediction with value forecasting in one pipeline.
- Evaluate with temporal holdout (2023-2025) rather than only cross-validation.

## Future scope of the paper
Not stated in the abstract.

## How to apply it in our paper
- Build binary activation targets (RCA > 1 or export > threshold) for Bangladesh HS products.
- Train tree-based classifiers using relatedness features, evaluate against an autocorrelation baseline.
- Use outputs for the export-diversification section.
