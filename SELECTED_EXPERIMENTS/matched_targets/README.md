# Target-matched motor adaptation

This secondary analysis tests whether a published behavioral contrast persists when baseline horizontal pointing error is centered separately for each matching target position. It uses 30 participants in three groups. The primary between-group comparison uses 10 control and 10 altered-expectation participants. Each person has equal weight, and each of the seven exact target positions receives equal weight per person. The primary endpoint excludes the first post-exposure trial, as in the source persistence analysis.

The program checks the original publisher-hosted CSV by byte length, SHA-256, and MD5. It reads group and behavioral fields into memory and reports only aggregates. It verifies the original derived metrics, enumerates all 184,756 group assignments for the primary two-sided permutation test, and performs 20,000 person-level bootstrap replicates with seed 56601. The observed difference is 0.4859603175 cm. The 95% percentile interval is [0.2303363095, 0.7588116071] cm and the permutation numerator is 476. Interpretation is restricted to this source cohort and endpoint.

```text
python SELECTED_EXPERIMENTS/matched_targets/run.py --download
```

Use --input PATH instead for the unmodified source CSV. [Source and CC BY 4.0 terms](https://depositonce.tu-berlin.de/items/475cd2ac-9e33-479c-9d40-eb49f7a0ae9f/full) · [Primary article](https://doi.org/10.1007/s10055-024-00957-6)
