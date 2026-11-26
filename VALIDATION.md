# Release-preparation validation

## Executed checks

| Check | Status |
|---|---|
| Python syntax | PASS — 6 source files parsed |
| `availability_bounds` | PASS — exact expected-output checks, including 648 grid comparisons |
| `virtual_provenance` | PASS — exact expected-output checks, including main and stress cases |
| Archival examples (`matched_targets`, `two_day_washout`, `force_geometry`) | Not run in this validation; external inputs are required |
| Hosted GitHub Actions | Not run; repository has not been published by this validation |

Environment: Python 3.13.5, NumPy 2.3.5, h5py 3.15.1.

Command executed from the repository root:

```text
python -B SELECTED_EXPERIMENTS/verify_offline.py
```

Observed output:

```text
availability_bounds: exact checks passed
virtual_provenance: exact checks passed
```

The checks reproduce specified computational outputs. They do not establish scientific novelty, external peer review, institutional affiliation, hardware safety, or biological feasibility. The archival claims retain the scope and limitations in the original documentation.
