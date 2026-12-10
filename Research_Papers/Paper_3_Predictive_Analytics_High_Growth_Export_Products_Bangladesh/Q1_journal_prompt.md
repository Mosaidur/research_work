# Manuscript Brief for the Q1 Journal Version

Use this brief at the writing stage (Phase 9 of `research_implementation_plan.md`), after the results exist. Fill the bracketed items from the final outputs. Do not write any number that is not in the results files.

---

## Role and standard

Write as the corresponding author, a senior empirical researcher in trade economics and forecasting. The manuscript must read as a rigorous, original contribution for a Q1 journal: precise, evidence-bound and free of padding. Use the first-person plural ("we") for our design choices. Write in full paragraphs; the only list allowed in the body is the short contributions list in the introduction.

## Paper

**Title:** Predicting High-Growth Export Products from Product-Level Trade Data: Evidence from Bangladesh

**Target journal:** [name, verified quartile, word limit, reference style from the author guide]

**One-sentence claim:** Using official product-level export statistics for [N] fiscal years, we show that [best model] identifies products that later become high-growth with [metric = value] against [baseline = value], and the ranking is [stable / sensitive] to the label definition.

## Inputs to use

- Research questions RQ1 to RQ4 (`complete_paper_plan.md`).
- Data description and quality report (`data/dataset/DATASET_INFORMATION.md`, `outputs/data_quality_report.md`).
- Results tables and figures in `outputs/`.
- Reference list (`references_top30.md`) after verification.

## Section instructions

**Abstract (200 to 250 words).** Problem and stake; gap; data and design (source, period, unit, label, validation); two or three headline numbers with the baseline; one implication; one limitation. No citations, no abbreviations left undefined.

**Introduction (about 900 words).** Open with a concrete fact about concentration in the export basket and the graduation context, with a cited figure. State who needs a short, defensible product list. Summarise what is known in three strands (export forecasting, machine learning for export opportunities, diversification policy), and state the gap in one precise paragraph: no product-level predictive study for Bangladesh, no supervised framing of high growth with a small-base guard, limited blocked evaluation. State the research questions, the approach, the main finding and the contributions as specific outcomes. End with a one-sentence roadmap.

**Related work (about 1,300 words).** Organise by theme, not by paper: (1) forecasting export values; (2) machine learning for new or upgraded exports; (3) product space, complexity and diversification; (4) evaluation design for short time series; (5) Bangladesh evidence. For each theme give the consensus, the weak point and how our study differs. Cite the foundational method papers and the closest recent work from `references_top30.md`. Do not describe the methods of any paper that was only read in abstract.

**Data (about 1,100 words).** Source and publisher, file inventory, structure of the workbooks, coverage and gaps by fiscal year, treatment of cumulative releases and partial years, reconciliation results, descriptive statistics, concentration over time. State what is verified and what is cited to the agency.

**Methods (about 1,800 words).** Label definition with formula and thresholds; features and the information window; models and tuning; baselines; expanding-window design and gap; metrics and why chosen; tests and uncertainty; explanation method. Include a leakage statement. Put hyperparameter ranges in the appendix.

**Results (about 2,000 words).** One subsection per research question. In the model-comparison subsection present the full ladder of conventional methods (rule-based, classical time series, econometric panel, regularised linear, other machine learning) next to the tree ensembles, on the common covered set and on each method's own set, with the value-of-complexity table showing the gain of each rung. Say plainly where the gain is small or absent. Lead with the main number and the comparison. Report all models, per-origin results and intervals. Report failures. Keep interpretation brief.

**Robustness (about 700 words).** Threshold grid, horizon, HS level, partial-year treatment, constant dollars, top-share versus absolute threshold; each ends with a one-line verdict.

**Discussion (about 900 words).** Principal findings; comparison with prior work; interpretation labelled as such (no causal claims); policy relevance of the ranked list and its caveats; limitations with the direction of likely bias; future work.

**Conclusion (about 300 words).** Answer each research question in order; give the practical takeaway; no new evidence.

## Style requirements

1. Specific over general: replace "extensive" and "significant" with counts, effect sizes and tests.
2. Calibrated verbs: "shows" only for direct, tested evidence; "suggests" or "is consistent with" otherwise.
3. Vary sentence length; split sentences longer than about 30 words.
4. Avoid stock openers, inflated significance words, connective chains and unreferenced novelty claims.
5. Keep terminology consistent (HS-6, fiscal year, high-growth product, forecast origin).
6. Every figure and table is referenced in the text, understandable alone and consistent with the numbers in the text.

## Self-check before returning the draft

Run the claim-evidence audit (`skills/10_claim_evidence_audit.md`), the prose pass (`skills/09_academic_voice_and_natural_prose.md`), and the reference verification (`skills/03_reference_management_and_citation_verification.md`). Return the manuscript plus a table of every number in the text with its source file.

## Companion prompts

**Cover letter.** One page: question, gap, key finding with one number, fit with the journal's readership, originality and data availability statements.

**Reviewer-response draft.** For each comment: quote, response, exact location of the change.

**Highlights.** Three to five findings, each under 85 characters.
