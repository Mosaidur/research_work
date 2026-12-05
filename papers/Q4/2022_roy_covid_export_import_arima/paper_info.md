# Paper info

## Title
Impact of COVID-19 on Major Items of Export and Import in Bangladesh

## Authors
Mitu Rani Roy; Farin Haider Borsha; Sefatul Karim (Department of Economics, Jagannath University, Dhaka)

## Year
2022 (Vol. 4, No. 1, December 2022)

## Journal/Venue
Journal of Economics series of Jagannath University, Dhaka (journal header text garbled in the PDF; ISSN 2707-0698 as printed; pp. 95-111). Exact journal title: Not accessed / not stated (verify from journal site).

## Journal or conference type & quality
Regional (Bangladesh university) journal. Quartile/rank: unranked/unknown (not verified; treat as Q4-tier by project convention only).

## Paper type
Empirical forecasting study (time-series, COVID-impact framing)

## Link
[PDF at Jagannath University journal site](https://jnu.ac.bd/journal/assets/pdf/4_1_486.pdf) (DOI: Not accessed / not stated)

## Access level
Full text read (PDF text extracted locally; first pages, data, method, results and conclusion sections inspected).

## Abstract (paraphrased)
RMG makes up roughly 85% of Bangladesh's export earnings, and most export destinations were hit hard by COVID-19. Using quarterly data (2011-2019) on three export items and five import items, the authors fit ARIMA and several exponential-smoothing models to project post-pandemic trade. Forecasts show a sharp fall in exports and a mild fall in imports; the authors recommend productivity upgrading in RMG.

## Methodology
Quarterly series; unit-root testing (ADF, PP, KPSS); Box-Jenkins ARIMA as the linear model; Holt-Winters (no seasonal), single and double exponential smoothing as the non-linear models; forecasts compared qualitatively against IMF/Moody's expectations. Data are sums over the top-ten destinations; "snowball sampling" is mentioned for selecting variables.

## Models used
ARIMA(p,d,q); Holt-Winters no-seasonal; single exponential smoothing; double exponential smoothing; ADF/PP/KPSS tests.

## Dataset
Quarterly exports from Export Promotion Bureau (EPB), 2011-2019, for woven, knit and other made-up textile articles (HS two-digit, summed over top-10 destinations); quarterly imports from Bangladesh Bank, 2010-2019 (cotton, machinery, mineral fuels, man-made filaments, knitted fabrics).

## Results
Forecasts show a drastic export fall, especially woven and knit (the authors note that this is partly driven by two sharp final-quarter observations); other made-up textiles fall slightly; imports decline slightly. FY2019-20 RMG earnings are cited as down 18.12% year on year. The forecasts contradict more optimistic Moody's expectations quoted by the authors.

## Research gap
Very short sample (about 36 quarters), no out-of-sample accuracy metrics reported in the portions inspected, no ML models, aggregation to top-10 destinations only, no country-level or HS-4/6 granularity.

## Our possible contribution (bullets)
- Replace 36 quarterly points with FY2010-2026 EPB monthly/annual data at country x HS level.
- Report rolling-origin accuracy (MASE/RMSE) instead of narrative plausibility.
- Add ML/global models and hierarchical reconciliation across country and HS levels.
- Treat the COVID shock explicitly (intervention dummies / structural-break handling).

## Novelty angles for our paper (bullets)
- Country-wise and HS-product-level forecasting rather than three aggregated items.
- Benchmark against this paper's ARIMA / Holt-Winters baselines on the same EPB source.
- Quantify how a shock at the end of the training window biases extrapolation (their own caveat).

## Future scope of the paper
Authors suggest policy on RMG productivity; further scope in the paper itself (longer data, more variables): Not accessed / not stated beyond the conclusion inspected.

## How to apply it in our paper (bullets)
- Use as a regional-literature baseline and as justification for EPB as a data source.
- Reproduce its ARIMA/ETS pipeline as a naive benchmark.
- Cite for COVID-period behaviour of woven/knit exports.
