# Implementation plan: Rice production forecasting, conventional vs hybrid (Momin et al., IEOM 2025) on EPB exports

**Access basis: ABSTRACT ONLY (IEOM index page).** Known: 16 conventional and hybrid models; ARIMA, ETS, ANN, TBATS; hybrids ARIMA+ARNN, ARIMA+ANN, ARIMA+WARIMA, STL+ARIMA, THETA-based combinations; seven metrics (MSE, RMSE, MAE, MPE, MAPE, MASE, SMAPE); data 1970-2023 by season; ARIMA+ARNN best (MSE 3.739646), STL+ARIMA worst (562.6725). The full list of 16 models, hybridisation recipes, network sizes and splits are not stated: [CONFIRM]. Rice is non-export and annual/seasonal, so this is a protocol template.

## 1. Goal
Run a wide model bake-off with the same multi-metric protocol on EPB export series and test whether ARIMA+neural-residual hybrids beat single models. Add export-specific diagnostics (zero-inflation, intermittency) the paper does not consider.

## 2. Data required and EPB mapping
- Monthly de-cumulated `value_usd` (FY2010-11 onward), plus annual FY totals for a longer-horizon variant.
- Series sets: total; top 20 countries; top 15 HS2 chapters; sampled country x HS2 and HS4 series spanning dense to intermittent.
- Seasons analogue: fiscal quarters or the three fiscal-month blocks are optional; main frequency monthly (m=12).

## 3. Preprocessing specific to this method
1. De-cumulate, fix negatives, regular monthly grid; log1p for neural components.
2. Scale to [0,1] or z-score using train-only stats for ANN/ARNN inputs; lag order selected by PACF/AIC (e.g. 12-24).
3. Wavelet (WARIMA) needs dyadic-friendly lengths; decide padding/truncation, e.g. use 128 or 192 points ([CONFIRM] method details).
4. Classify each series by intermittency (ADI/CV2) to report results by class; exclude all-zero series.
5. Series with MPE/MAPE problems (zeros) flagged; compute MASE/SMAPE as primary.

## 4. Method implementation steps
1. Single models: naive/seasonal naive, ARIMA/SARIMA, ETS, THETA, TBATS, ANN (MLP on lags; size 1 hidden layer 8-32 units), ARNN (autoregressive neural network, nnetar-style).
2. Hybrids (Zhang-style residual scheme): fit ARIMA, take in-sample residuals, model with ANN/ARNN, forecast = ARIMA + NN residual forecast. Variants: ARIMA+ANN, ARIMA+ARNN, ARIMA+WARIMA (wavelet-decompose residuals, ARIMA on components), STL+ARIMA, THETA+ANN/ARNN, ETS+ANN.
3. Aim for ~16 models total to mirror the benchmark; record which exactly after full-text check.
4. Neural settings: repeats 20 networks averaged (nnetar default), size and decay by CV on validation; early stopping; seeds fixed.
5. Add comparators outside the paper: LightGBM global, LSTM, PatchTST/Chronos zero-shot.
6. Compute all seven metrics per series per origin; aggregate by median and by series class; rank models with a Friedman/Nemenyi test.

## 5. Validation design
- Rolling origin with 12-month horizon, origins annually from FY2018-19; final holdout last 2-3 FYs.
- Also replicate a simple fixed-split (e.g. last 12-24 months as test) to resemble the paper.
- Primary metrics: MASE, SMAPE, RMSE; report MSE/MAE/MPE/MAPE where valid. DM tests vs seasonal naive.

## 6. Libraries/tools
Python `statsforecast` (ARIMA, ETS, Theta, TBATS), statsmodels, PyWavelets, scikit-learn/PyTorch for ANN/ARNN, `tensorflow` optional; R `forecast` (nnetar, tbats, thetaf) as a cross-check; `scikit-posthocs`.

## 7. Risks and limitations
- Paper's series are long (54 annual points per season); ours are 190 monthly points with breaks, so findings may not transfer.
- Hybrid residual learning overfits on short data; STL+ARIMA instability seen in the paper may recur.
- MPE/MAPE undefined with zeros; MSE scale-dependent across series.
- Computational load of 16 models x thousands of series; subsample for large panels.

## 8. Effort estimate and deliverables
~8-10 days: model library and wrappers 4, running across series 2, aggregation/statistical tests 1-2, write-up 1-2.
Deliverables: model-by-metric table, ranking figure, hybrid vs single comparison by series class, code.

## 9. Confirm in the full text
- Complete list of the 16 models and definitions of each hybrid (ARNN, WARIMA specifics).
- Train/test split, forecast horizon, neural hyperparameters, lag selection.
- Season-wise results and metric formulas (MPE sign convention, MASE scaling).
- Whether statistical significance tests were applied.
