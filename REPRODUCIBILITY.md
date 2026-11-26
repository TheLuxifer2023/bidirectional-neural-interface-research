# Reproducibility

## Setup

The original research documentation records Python 3.12.10, NumPy 2.5.5, and h5py 3.16.0. The release-preparation checks additionally passed with Python 3.13.5, NumPy 2.3.5, and h5py 3.15.1. Only NumPy is needed for the virtual provenance and matched-target calculations. The availability and two-day washout programs use the standard library. The force geometry audit also uses h5py.

```text
python -m venv .venv
```

Activate the environment. On Linux or macOS use `source .venv/bin/activate`. In PowerShell use `.\.venv\Scripts\Activate.ps1` or invoke `.venv\Scripts\python.exe` directly. Then install dependencies.

```text
python -m pip install -r requirements.txt
```

The offline CI uses NumPy 2.3.5, matching the release-preparation verification. To attempt replication of the original recorded environment, use the originally reported versions when available.

## Run the exact models

From the repository root:

```text
python SELECTED_EXPERIMENTS/availability_bounds/run.py
python SELECTED_EXPERIMENTS/virtual_provenance/run.py
```

Both runs are offline. They enumerate model states or prove sharp bounds with checked witnesses. The JSON output includes exact fractions.

To run both experiments and check their exact outputs in one command:

```text
python -B SELECTED_EXPERIMENTS/verify_offline.py
```

This is the command configured in GitHub Actions. It checks numerical bounds, encoder counts, primary and stress-case accuracy, and the duplicate-confirmation control against explicit expected values. The computations use the standard library and NumPy after dependency installation. They require no archived inputs. Both examples were rerun successfully during release preparation. See [validation report](VALIDATION.md). [Workflow](.github/workflows/offline-reproduction.yml) · [Authorship and verification scope](AUTHORS.md)

## Run the archival analyses

```text
python SELECTED_EXPERIMENTS/matched_targets/run.py --download
python SELECTED_EXPERIMENTS/two_day_washout/run.py --download
python SELECTED_EXPERIMENTS/force_geometry/run.py --archive data/S1.zip
```

The first two commands explicitly request the named authorized inputs at the original hosts. The matched-target analysis needs 14,132 bytes. The washout analysis needs 128 small behavioral event tables totaling 1,618,235 bytes. For offline runs, pass the original DepositOnce CSV with `--input`, or supply the pinned OpenNeuro files with `--input-dir`. The HybridNeuro archive is a separate upstream download of 1.46 GB. Obtain it through its provider and pass its path. Check the corresponding experiment page for rights and hashes before acquisition. [Experiment index](SELECTED_EXPERIMENTS/README.md) · [Source details](REFERENCES.md)

Every script emits aggregate JSON to standard output. If retaining it, redirect it to a local directory intended for generated outputs. The analyses do not require API credentials, a cloud account, a GPU, or proprietary analysis software. A source or checksum mismatch is an input problem. Keep the failure distinct from an experimental negative result.

## Expected checks

| Example | Quantitative check |
|---|---|
| Availability bounds | Lower unconditional bound 54441761/121550625. Lower conditioned bound 13/16. All 648 grid controls pass. |
| Virtual request provenance | 65,536 fixed encoders per regime. Main adaptive 766965/1048576, fixed 20355/32768. Duplicate-with-false-independence error rate among issued decisions 473/2048. |
| Matched targets | 476 extreme assignments of 184,756. Difference 0.4859603175 cm. Bootstrap interval [0.2303363095, 0.7588116071] cm at the recorded seed. |
| Two-day washout | 128 verified event tables. 35,313 valid of 35,840 scheduled rows. Primary two-day bound 11–15 of 32. Baseline control 0–1. |
| Force geometry | 2,048 Hz, 53,763 samples, 64 EEG and 64 active EMG channels, 51,248 adjacent finite AUX changes. |

Exact integer counts and rational outputs should match exactly. Compare floating-point summaries to the recorded precision. Review each experiment's endpoint and evidence limits before using a number in a new context.
