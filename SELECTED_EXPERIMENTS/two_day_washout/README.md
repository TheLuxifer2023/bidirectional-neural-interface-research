# Two-day motor washout

An archival test of cursor-angle aftereffects in one 32-person cohort. The primary windows contain 16 scheduled trials. A day passes if a baseline-centered early washout error opposes the initial rotation error by at least 5°, followed by late absolute error no greater than half the early magnitude. The signal defining the initial rotation direction must itself be at least 5°. Each required window needs 75% valid trials, using the source response-time criterion from 0.1 through 2.0 seconds. The same comparison is applied to two earlier baseline windows as a negative control. Eight- and 24-trial windows are sensitivity analyses.

Participants must pass on both days. A definite failure on either day determines a failure. Other indeterminate cases are carried into lower and upper bounds. The primary joint bound is [11, 15] of 32, the control bound is [0, 1], and 35,313 of 35,840 scheduled records pass the row-level validity rule. The preregistered target was 24 definite joint passes. The cursor result cannot establish movement-independent intent or subjective body ownership.

```text
python SELECTED_EXPERIMENTS/two_day_washout/run.py --download
```

Use --input-dir PATH for an authorized local copy of the pinned BIDS event tables or a flat cache named by rank, day, and task as documented in the code. Each file is verified by its exact Git blob checksum. The input manifest has public repository paths and hashes only. MRI, participant profiles, and event rows are excluded from this package. [Pinned OpenNeuro source, CC0](https://github.com/OpenNeuroDatasets/ds004021/tree/c220f4b343ebf50c6c13c5fc9d6c0cb3ef82b15c) · [Primary paper](https://doi.org/10.7554/eLife.74591)
