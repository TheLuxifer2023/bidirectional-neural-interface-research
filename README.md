[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24563608.svg)](https://doi.org/10.5281/zenodo.24563608)

# Bidirectional Neural Interface Research

**Version:** 0.1.0 — published on November 26, 2026. [Changelog](CHANGELOG.md) · [Validation report](VALIDATION.md)

A computational research program on what a bidirectional brain–computer interface can reliably observe, decide, and verify in an interactive virtual environment.

We study a loop in which a person selects an action, an interface estimates the request, a virtual system produces an effect, and independent evidence indicates what happened. The central question is whether the loop can distinguish correct execution from a wrong, stale, or merely acknowledged action before its deadline.

## Research scope

- **Input.** Evaluate EEG against timing, cue, EMG, force, and motion controls. Test transfer to held-out people, sessions, and tasks.
- **Feedback.** Separate event timing, measured physical output, and perceptual report for visual, auditory, tactile, and proprioceptive events.
- **Control.** Compare fixed and request-conditioned observations under equal budgets, delay, routing errors, and shared failure.
- **Adaptation.** Use archival behavior to test whether sensorimotor adjustments persist, reverse, or generalize.

The portfolio includes exact finite models, simulations, and secondary analyses. The examples are computational and use virtual outputs. Integrated biological bidirectionality and general-purpose neural control and perceptual feedback remain open.

## Selected findings

| Finding | Result and scope |
|---|---|
| Adaptive virtual observation | 73.14% correct decisions versus 62.12% for the best of 65,536 fixed encoders, under the specified finite model. |
| Confirmation provenance | Treating duplicate evidence as independent yielded 23.10% errors among released decisions in the modeled counterexample. |
| Joint availability | Sharp lower bounds of 44.79% or 81.25%, depending on the conditioning of the stated marginals. |

These are computational results, not evidence of a functioning biological interface. The [scientific results](SCIENTIFIC_RESULTS.md) also report archival reanalyses, null findings and limitations.

## Quick start

With Python installed, run from the repository root:

```bash
python -m pip install -r requirements.txt
python -B SELECTED_EXPERIMENTS/verify_offline.py
```

The two self-contained examples require no dataset downloads. See [reproduction instructions](REPRODUCIBILITY.md) for isolated environments, pinned inputs and additional experiments.

| Material | Contents |
|---|---|
| [Research abstract](RESEARCH_ABSTRACT.md) | Research question, methods, and main findings |
| [Methodology](METHODOLOGY.md) | Evidence standards, controls, rights, and AI disclosure |
| [Scientific results](SCIENTIFIC_RESULTS.md) | Numerical results, denominators, and scope |
| [Functional architecture](FUNCTIONAL_ARCHITECTURE.md) | Proposed interfaces and evidence for each component |
| [Roadmap](ROADMAP.md) | Milestones, evaluation criteria, and resource rationale for 6–12 months |
| [Selected experiments](SELECTED_EXPERIMENTS/README.md) | Self-contained scripts and expected aggregate outputs |
| [Reproducibility](REPRODUCIBILITY.md) | Setup, source acquisition, and verification |
| [References](REFERENCES.md) | Primary publications and source identifiers |

For a quick technical review, start with the two offline exact experiments. The archival analyses explain how to obtain eligible inputs from the original repositories. This package includes code, public source identifiers and checksums, and aggregate results.

## Computational reproduction

Both `availability_bounds` and `virtual_provenance` were rerun in a separate ChatGPT execution environment during release preparation. All exact output checks passed. This is computational reproduction, not independent scientific peer review. GitHub Actions is configured for the same checks; its hosted execution has not yet been verified. [Validation report](VALIDATION.md) · [Reproduction instructions](REPRODUCIBILITY.md) · [Workflow](.github/workflows/offline-reproduction.yml)

## Researcher Information

- **Research context:** Independent computational research; no institutional affiliation is claimed.
- **Researcher:** Daniil Tepliakov
- **ORCID iD:** [0009-0002-1536-6585](https://orcid.org/0009-0002-1536-6585)

[Authorship and contributions](AUTHORS.md) · [Citation metadata](CITATION.cff)

## AI disclosure

AI assistants supported literature discovery, design, implementation, drafting, and computational checks. Human review of claims, code, and data-use terms is part of release and any institutional submission. [Full disclosure](METHODOLOGY.md)

## License

The original research software is licensed under the [Apache License 2.0](LICENSE) (SPDX: `Apache-2.0`), as approved by the researcher. This grant covers the original software to the extent of the rights held by its licensor. Third-party materials and archival inputs retain their original terms. The scope of the grant and treatment of documentation are explained in the [licensing policy](LICENSE_POLICY.md). See also [sources and terms](REFERENCES.md).
