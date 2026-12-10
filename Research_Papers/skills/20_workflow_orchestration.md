# 20 Workflow Orchestration

**Use when:** running a paper from idea to publication, or deciding what to do next.

## Stage map

| Stage | Output | Skills |
|---|---|---|
| 0. Setup | Folder structure, logs, manifest | 13, 18 |
| 1. Question and design | Research plan, gap table, pre-analysis note | 01 |
| 2. Evidence | Search log, extraction table, reference library | 02, 03 |
| 3. Data | Panel, data dictionary, cleaning log | 13, 19 |
| 4. Analysis | Models, metrics, tests, explanations | 11, 12 |
| 5. Drafting | Full manuscript | 04, 05, 06, 07, 08 |
| 6. Editing | Prose pass, claim-evidence audit | 09, 10 |
| 7. Internal review | Review log, revisions | 15 |
| 8. Submission | Package and cover letter | 14, 17, 18 |
| 9. Revision | Response letter, updated manuscript | 16, 10 |

## Operating rules

1. Confirm the structure and plan before drafting; confirm each chapter before moving on.
2. Never invent data, results or references. Mark unverified items as unverified.
3. Every task ends with a check that produces evidence (counts, hashes, reconciliation, compile log).
4. Keep a dated decision log: thresholds, exclusions, model changes, reasons.
5. Freeze the analysis before final drafting; later changes go through the log and trigger a rerun of all exhibits.
6. Version everything: data manifest, code tag, manuscript version.

## Folder convention (per paper)

```
paper_folder/
  data/raw_data, data/dataset
  docs/ (plans, prompts, logs)
  code/ or notebooks/
  outputs/figures, outputs/tables
  manuscript/ (tex, bib)
```

## Definition of done for the whole paper

All research questions answered by exhibits; all numbers regenerate from raw data with one run; claim-evidence audit passed; references verified; declarations complete; journal format checked.
