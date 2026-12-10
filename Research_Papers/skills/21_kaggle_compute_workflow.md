# 21 Kaggle Compute Workflow

**Use when:** model runs are too heavy for the local machine, or a reproducible hosted environment is wanted.

## Setup

1. Install the command-line tool (`pip install kaggle`, or conda) and confirm with `kaggle --version`.
2. Create an API token in the Kaggle account settings. Store it where the tool expects it (the `.kaggle` folder in the user's home directory, or the documented environment variable). Never commit it, paste it into notes, or print it in logs.
3. Test: `kaggle datasets list --mine`.

## Data

- Upload only derived tables, as a **private** dataset: `kaggle datasets create -p <folder>` with a `dataset-metadata.json`; later `kaggle datasets version -p <folder> -m "message"`.
- Check the data provider's terms before uploading raw files. Keep the dataset version number in the run log.

## Notebooks (kernels)

- One kernel per job: `kernel-metadata.json` names the dataset source, language, private visibility and accelerator.
- `kaggle kernels push -p <folder>` to run, `kaggle kernels status <owner>/<slug>` to check, `kaggle kernels output <owner>/<slug> -p <dir>` to download.
- Write results to the working output folder; save intermediate files so an interrupted session can resume. Check the current session-length and weekly quota limits on the site.

## Reproducibility

- Fixed seeds, pinned or recorded package versions, recorded dataset version and kernel version.
- Run a small subset locally and on Kaggle with the same seed; metrics must match.
- Keep downloaded outputs under `outputs/kaggle/<slug>/` and never edit them by hand.

## Security

Treat the token as a password. Revoke and recreate it if it is ever exposed.
