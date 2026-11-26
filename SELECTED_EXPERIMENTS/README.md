# Selected reproducible experiments

The examples below have independent entry points. Scripts write aggregate JSON to standard output. Source acquisition is explicit and dataset files stay outside the release. [Setup and verification](../REPRODUCIBILITY.md)

| Experiment | Evidence | Inputs | Output |
|---|---|---|---|
| [Virtual request provenance](virtual_provenance/README.md) | Exact finite-model enumeration | Defined in code | Policy accuracy, coverage, and outcome errors |
| [Joint availability bounds](availability_bounds/README.md) | Exact arithmetic and witnesses | Defined in code | Sharp lower and upper coverage bounds |
| [Target-matched motor adaptation](matched_targets/README.md) | Human behavioral reanalysis | DepositOnce CSV, 14,132 bytes | Person-level bootstrap and exact permutation |
| [Two-day motor washout](two_day_washout/README.md) | Human behavioral reanalysis | 128 pinned OpenNeuro event tables, 1,618,235 bytes | Missingness bounds and negative control |
| [EEG, EMG, and force geometry](force_geometry/README.md) | Human technical audit | Authorized HybridNeuro ZIP, 1.46 GB | Identical sample counts and force diagnostics |

The numerical checks cover the stated derivations and reproductions. Biological generalization, hardware safety, and reported perceptual outcomes require distinct evidence.
