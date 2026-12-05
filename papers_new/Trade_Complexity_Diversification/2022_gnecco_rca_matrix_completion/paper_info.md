# A machine learning approach to economic complexity based on matrix completion

- **Authors:** Giorgio Gnecco, Federico Nutarelli, Massimo Riccaboni (confirmed in Crossref; an earlier draft had a wrong middle initial and first name)
- **Year:** 2022
- **Venue:** Scientific Reports, vol. 12(1) (confirmed in Crossref)
- **Publisher:** Nature Portfolio
- **DOI:** [10.1038/s41598-022-13206-0](https://doi.org/10.1038/s41598-022-13206-0)
- **Links:** [PubMed Central PMC9187690](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9187690/)
- **Peer-reviewed:** Yes (journal).
- **Relevance:** Topic 2 and 3 (machine learning to predict which products a country will export competitively, from the RCA matrix).
- **Access level:** Search summary and PMC metadata; full text not read.
- **Summary:** Uses matrix completion to reconstruct the RCA matrix; reports better classification performance than earlier ML approaches to economic complexity.
- **Research gap contribution:** Benchmark for an RCA-based classification target (RCA ≥ 1) on HS-8 Bangladesh data.

## Full-text notes (round 15)
- **Version read:** PMC HTML (PMC9187690); methods and results up to the ROC section verbatim; the rest from a summary.
- **Method:** soft-impute matrix completion (nuclear-norm penalty); 1,000 random train/validation/test splits; 30% of entries missing; binary classifier at RCA >= 1; a MONEY index combining country-level AUC weights.
- **Data:** HS 1992 4-digit; 119 countries and 1,243 products; year 2018 for the main results.
- **Results:** global AUC 0.81 and balanced accuracy 0.75 at threshold 0.5 (verbatim); HS-6 AUC 0.72 (summary); Kendall tau vs GENEPY 0.73 and vs ECI 0.61 (summary).
- **Limitations (summary):** matrix completion is not yet a reliable tool for imputing missing values; results rest on a single year.
