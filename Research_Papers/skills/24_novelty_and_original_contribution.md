# 24 Novelty and Original Contribution

**Use when:** defining what is new, writing the novelty claims, and checking them before submission.

## What counts as novelty in an applied forecasting paper

| Type | Test |
|---|---|
| New problem framing | The task or target was not defined this way before (documented by the search log) |
| New data | A source or level of detail not previously used for the question |
| New method or label design | A rule or model component that changes results, shown by an ablation |
| New evidence | A comparison or finding that changes what readers believe, with uncertainty |
| New artefact | A pipeline, benchmark or ranked list others can reuse |

Novelty is claimed per element, not for the whole paper.

## Procedure

1. List 4 to 6 candidate novelty elements.
2. For each, find the three closest prior papers and write one sentence on how yours differs.
3. Build the **novelty matrix**: rows are the closest papers, columns are the dimensions (target, data level, country, label design, baselines, validation design, explanation); mark what each paper does. The empty cells that your paper fills are the novelty.
4. Add an **ablation** for any claimed method novelty (remove the minimum-base rule, remove the market-breadth feature, and so on) and report the change.
5. Write each claim in measured form: "To our knowledge, none of the [N] studies we reviewed defines ... (search log, date)". Avoid "first" unless the search log supports it.
6. Pair each claim with a result that shows it matters (a number, a test, a figure).

## Novelty statement template (introduction, last paragraph before the roadmap)

"This paper makes four contributions. First, we define [element] and show that [result with number]. Second, ... Third, ... Fourth, ..."

## Check before submission

- Every novelty sentence has a matrix row, a search-log entry and a result.
- The abstract, introduction, discussion and conclusion state the same contributions.
- The novelty is stated in terms of what the reader can do differently, not in terms of effort ("extensive").
