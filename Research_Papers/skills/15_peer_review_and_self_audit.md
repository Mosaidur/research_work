# 15 Peer Review and Self-Audit

**Use when:** the draft is complete and you want to review it as a hostile but fair referee.

## Referee questions

**Contribution**
- What exactly is new, relative to the 3 closest papers?
- Would the result change a decision or a method choice?

**Design**
- Is the target well defined and not an artefact of small bases or reclassification?
- Is there leakage anywhere between features, labels and tuning?
- Are baselines strong and tuned fairly?
- Is the number of independent forecast origins large enough to support the claims?

**Evidence**
- Are differences between models tested and are intervals shown?
- Are results stable across thresholds, horizons, aggregation levels and seeds?
- Do figures and tables match the text?

**Exposition**
- Could a reader reproduce the pipeline from the paper and repository?
- Are limitations honest and specific?
- Is the policy relevance proportionate to the evidence?

## Two-stage review of each chapter

1. Compliance: word limit, structure, reference style, figure resolution, declarations.
2. Quality: claim-evidence audit (skill 10), prose edit (skill 09), consistency of numbers.

## Scoring grid (1 to 5)

Originality, rigour, clarity, significance, reproducibility, presentation. Any score of 2 or below blocks submission until addressed.

## Process

- Ask two colleagues outside the project to read the abstract and introduction only and say what the paper claims; compare with what you intended.
- Keep the review notes in `review_log.md` with the action taken for each comment.
- Re-run the full pipeline from raw files before submission to confirm the numbers.
