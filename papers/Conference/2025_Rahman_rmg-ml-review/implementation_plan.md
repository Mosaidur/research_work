# Implementation plan: Review of ML in RMG industries (Rahman et al., IEOM 2025) as it relates to EPB exports

**Access basis: ABSTRACT ONLY.** This is a literature review of shop-floor ML (procurement, inspection, pattern making, cutting, sewing, finishing, QC, plus IoT/Big Data for demand forecasting and logistics); only CNN is named. It has no dataset, estimator, or results, so there is no method to reimplement. Review databases, inclusion criteria, and the demand-forecasting section are not in paper_info.md: [CONFIRM]. This plan therefore describes how to use the review (positioning and a small structured literature extension), not a model.

## 1. Goal
Use the review to (a) justify ML for RMG export demand forecasting, (b) show that the review's scope is production-side and leaves destination-level export forecasting open, and (c) derive a checklist of ML techniques to include in our benchmark. The EPB deliverable linked to it is the RMG-focused forecasting module (HS 61, 62, 63) by destination.

## 2. Data required and EPB mapping
- No data are required by the paper itself.
- For our RMG module: `hs_code` chapters 61 (knit), 62 (woven), 63 (made-ups) at HS2, HS4 (e.g. 6109, 6110, 6203, 6204) and HS6; `country_iso2`; monthly `value_usd`; fiscal-month seasonality (peak seasons by buyer calendar).
- Literature matrix (spreadsheet): paper, RMG stage, ML technique, data, horizon, gap.

## 3. Preprocessing specific to this method
1. RMG isolation: filter HS 61/62/63 (and 42/64 optionally) from the parsed long table; compute RMG share of total and by country (EU, US, UK).
2. Separate knit vs woven series; apply HS concordance for HS2012/2017/2022 changes at HS6.
3. For the review matrix: extract the paper's reference list (once full text is available) and tag items by task (demand forecasting, quality control, scheduling).
4. De-cumulate and clean RMG series as in the master pipeline.

## 4. Implementation steps
1. Read the full review; extract all ML demand-forecasting references and the stated gaps/recommendations into a structured table.
2. Map each cited technique to a candidate model in our benchmark (e.g. ANN/LSTM/SVR/RF/XGBoost/ARIMA hybrids) and record availability of Bangladesh data.
3. Build the RMG export dataset (HS 61/62/63 x top destinations) and a minimal benchmark: seasonal naive, ETS, SARIMA, LightGBM, LSTM.
4. Write a short gap statement: the review covers factory-level ML and not national, destination-level export forecasting (to be verified against the full text).
5. Optional: tie RMG export forecasts to production planning implications (lead time vs forecast horizon) in the discussion.

## 5. Validation design
- For the benchmark: rolling origin by fiscal year, last 2-3 FYs as test; MASE, WAPE, sMAPE, RMSE, by country and HS4.
- For the review component: no validation; use explicit search/selection notes if a mini-review is written.

## 6. Libraries/tools
pandas, statsforecast, LightGBM, PyTorch (for the benchmark); Zotero/spreadsheet for the literature matrix.

## 7. Risks and limitations
- Abstract-only access; claims about its coverage and gaps could be wrong or overstated.
- Review is about production processes; weak direct evidence for export forecasting; cite only for context.
- Author attribution was inconsistent between IEOM pages; verify before citing.
- Unranked venue.

## 8. Effort estimate and deliverables
~2-3 days (literature extraction and positioning) plus 3-4 days if the RMG benchmark module is built here.
Deliverables: literature matrix, related-work paragraph, RMG HS 61/62/63 dataset slice, optional baseline results.

## 9. Confirm in the full text
- Review methodology (databases, years, inclusion criteria) and number of papers.
- Whether demand forecasting and supply-chain/export forecasting sections exist and which ML models they cite.
- The listed gaps and recommendations; whether destination-level or export demand forecasting is mentioned.
- Correct author list.
