# An interpretable machine learning workflow with an application to economic forecasting

- **Authors:** Marcus Buckmann, Andreas Joseph
- **Year:** 2022
- **Venue:** Bank of England Staff Working Paper No. 984
- **Publisher:** Bank of England
- **DOI:** [10.2139/ssrn.4130517](https://doi.org/10.2139/ssrn.4130517) (SSRN record, confirmed in Crossref; the Bank of England Staff Working Paper No. 984 is the same work)
- **Link:** [Bank of England working paper](https://www.bankofengland.co.uk/working-paper/2022/an-interpretable-machine-learning-workflow-with-an-application-to-economic-forecasting)
- **Peer-reviewed:** No (central-bank working paper).
- **Relevance:** Topic 1 and 5. A three-step workflow: model comparison, feature importance, and statistical inference on Shapley decompositions. Directly matches the plan's SHAP-based analysis.
- **Access level:** Landing page read. PDF was encrypted and not readable in this round.
- **Summary:** Forecasts US unemployment one year ahead with FRED-MD. Gradient boosting and neural networks outperform linear models; a small set of expert-selected variables gives the best trade-off between interpretability and performance. Code reported on GitHub.
- **Research gap contribution:** Workflow template for reporting SHAP results with statistical tests, applicable to HS-8 export forecasts.

## Full-text notes (round 16, from the PDF)
- **Method:** three steps: a model horse race (AR, OLS, ridge, lasso, random forest, GBM, SVR, neural net); Shapley values (kernel SHAP with 2,000 coalitions) against permutation importance; Shapley regression. Cross-validation is block-based with a 100-configuration random search.
- **Data:** FRED-MD US monthly data (vintages 1959-2019); target is the 12-month change in unemployment; 359 pseudo out-of-sample forecasts from January 1990 to November 2019.
- **Results:** MAE 1990-2019: GBM 0.559, SVR 0.565, random forest 0.581, neural net 0.589, AR(1) 0.608, lasso 0.637, ridge 0.639, OLS 0.648. Post-GFC GBM 0.718 vs ridge 0.886.
- **Limitations (stated):** results are sensitive to the random seed and CV type; many features weaken the Shapley regression; PCA components lose interpretability. The appendix was only partly read.
