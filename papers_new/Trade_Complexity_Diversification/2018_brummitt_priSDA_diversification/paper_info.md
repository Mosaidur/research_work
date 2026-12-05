# Machine-learned patterns suggest that diversification drives economic development

- **Authors:** Charles D. Brummitt, Andres Gomez-Lievano, Ricardo Hausmann, Matthew H. Bonds
- **Year:** 2018
- **Venue:** arXiv preprint (physics.soc-ph); journal version not shown
- **Publisher:** arXiv
- **DOI:** arXiv-issued 10.48550/arXiv.1812.03534
- **Link:** [arXiv 1812.03534](https://arxiv.org/abs/1812.03534)
- **Peer-reviewed:** No (preprint at time of reading). Check for a journal version before citing as peer-reviewed.
- **Relevance:** Topics 2 and 3 (diversification and growth, machine learning on export baskets).
- **Access level:** Abstract only.
- **Abstract summary:** Introduces Principal Smooth-Dynamics Analysis (PriSDA), a machine-learning method on export-basket data coupled with per-capita income; reports that basket diversity dominates and diversification precedes growth.
- **Dataset:** "55 years of data on countries' exports" (source and coverage not shown).
- **Research gap contribution:** Machine learning on country-level baskets; not on product-level HS-8 data for one country.

## Full-text notes (round 12)
- **Version read:** arXiv HTML for Methods, Results, Discussion and SI-1 to SI-3.1 (verbatim). Later supplementary sections come from a summary that conflicts with itself on the first training window.
- **Models:** PCA on 59 product categories (first component 57.2% of variance); cubic smoothing-spline GAMs with a signed square-root link; smoothing chosen by nested time-ordered CV.
- **Data:** UN COMTRADE via the Harvard Atlas cleaned data, SITC Rev. 2, annual 1962-2016; 138 countries and 665 products after filters; population from the World Bank.
- **Results:** out-of-sample R² about -0.03 to 0.04 (weak); long-run growth forecasts: middle-income about 1.5-2% a year, poorest 0-1%, richest 0-0.5%. The growth intercept correlates with the Product Complexity Index (rho = 0.81).
- **Limitations (authors):** the models are better for interpretable insights than for competitive prediction; joint prediction of baskets and income is hard; noisy data with outliers.
- **Use for us:** a caution: basket-level growth prediction from aggregate data has weak out-of-sample fit, so set expectations for HS-8 models.
