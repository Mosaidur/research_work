# Forecasting exports in selected OECD countries and Iran using MLP Artificial Neural Network

- **Authors:** Soheila Khajoui, Saeid Dehyadegari, Sayyed Abdolmajid Jalaee
- **Year:** 2023
- **Venue:** arXiv preprint (econ.GN)
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.2312.15535
- **Link:** [arXiv 2312.15535](https://arxiv.org/abs/2312.15535)
- **Peer-reviewed:** No (preprint).
- **Relevance:** Topic 1 (ANN export forecasting). Same author group as the LSTM import paper already saved (2402.01648). Low methodological rigour; use as background only.
- **Access level:** Abstract page read; PDF not read.
- **Method:** MLP neural network in Python; 75/25 train/test split; annual exports 1970-2019; forecasts for 2021-2025.
- **Results:** Claims "99% accuracy" without defining the metric. **Treat as unverified.**
- **Research gap contribution:** Shows weak evaluation reporting to avoid; compare with proper baselines in our work.

## Full-text notes (round 12)
- **Version read:** abstract only. arXiv HTML returned 404; the PDF could not be read.
- **Method (abstract):** MLP neural network in Python, 75/25 train/test split. Hyperparameters: not shown.
- **Data (abstract):** exports of selected OECD countries and Iran, 1970-2019; number of countries and source not shown.
- **Result:** "evaluated with 99% accuracy", metric not defined. Treat as unverified.

## Full-text notes (round 16, extracted from the PDF)
- **Version read:** arXiv PDF text extracted locally; full text.
- **Method:** one-hidden-layer MLP with ReLU, Adam, 200 epochs, MSE loss, min-max scaling, 75/25 split; single configuration chosen by trial; no benchmark models.
- **Data:** annual exports 1970-2019 for 10 countries (World Bank), about 200 seasonal points each; forecasts 2021-2025 (Table 3).
- **Results:** test MSE 0.00014-0.00073, MAE 0.006-0.016; train/test slope about 0.99.
- **The 99% claim:** not defined anywhere. The only sentence is in the k-fold paragraph ("the average accuracy is 99%"), which gives no K, fold results or formula. The error section lists MSE, RMSE, MAPE and MAE but never reports MAPE. The slope of about 0.99 is a fit, not an accuracy measure. Treat the 99% claim as unsupported.
- **Limitations:** no benchmark comparison; "Diz's formula" unexplained; COVID and policy claims not modelled.
