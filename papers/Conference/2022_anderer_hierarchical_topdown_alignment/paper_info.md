# Paper info

## Title
Hierarchical forecasting with a top-down alignment of independent-level forecasts

## Authors
Matthias Anderer; Feng Li

## Year
2022 (arXiv March 2021, v4 Dec 2021)

## Journal/Venue
International Journal of Forecasting, vol. 38(4), pp. 1405-1414 (a journal article, not a conference paper; placed in the Conference folder per the global/hierarchical forecasting slice). Approach developed in the M5 competition (2nd place).

## Journal or conference type & quality
Elsevier forecasting journal; quartile: claimed high-tier, verify.

## Paper type
Methods paper with empirical study (M5)

## Link
[DOI 10.1016/j.ijforecast.2021.12.015](https://doi.org/10.1016/j.ijforecast.2021.12.015) | [arXiv 2103.08250](https://arxiv.org/abs/2103.08250)

## Access level
Abstract / metadata only (arXiv page and RePEc listing).

## Abstract (paraphrased)
Forecasting hierarchies of intermittent series is hard, especially at the bottom. The authors forecast every level independently with N-BEATS for continuous upper levels and LightGBM for the intermittent bottom level, then align bottom forecasts top-down so they match upper levels. The method is a bottom-up variant that corrects hard-to-see bottom-level biases and placed second in M5.

## Methodology
Independent per-level models, then a top-down alignment step that rescales bottom-level forecasts to the upper-level forecasts.

## Models used
N-BEATS (upper levels); LightGBM (bottom level); alignment adjustment.

## Dataset
M5 Forecasting competition data (Walmart sales).

## Results
Reported as an empirical study with a second-place M5 outcome; detailed accuracy numbers: Not accessed / not stated.

## Research gap
Direct bottom-up and standard reconciliation underperform on intermittent bottom series.

## Our possible contribution (bullets)
- Apply the N-BEATS (aggregates) + LightGBM (sparse HS6 x country) combination to export data.
- Compare alignment with MinT reconciliation on EPB.

## Novelty angles for our paper (bullets)
- Intermittent trade flows (many zero country-product months) are a natural fit for the method.
- Fiscal-year seasonality in the top-level N-BEATS inputs.

## Future scope of the paper
Business planning use; further scope: Not accessed / not stated.

## How to apply it in our paper (bullets)
- Forecast total, chapter and country aggregates with N-BEATS; HS6 x country with LightGBM; align.
- Use as the strongest published recipe for the sparse bottom level.
