# Functional architecture

## Data flow

```text
Recorded inputs --> time and quality checks --> action estimate + uncertainty
                                                      |
Independent user authorization --> release gate ------+
                                                      v
                         observed effect <-- virtual action and state
                                                      |
                                                      v
                          sensory event representation --> feedback model
                                                      |
                            independently measured outcome and user report

User stop --> independent release gate --> idle and pending-event cancellation
```

Each observation needs a source, event identifier, time and uncertainty, deadline, and an explicit missingness state. A transport receipt, release authorization, measured effect, and perceptual report can originate from different systems. Retain expiry, stop, and idle outcomes in evaluation denominators.

| Component | Proposed contract | Current evidence |
|---|---|---|
| Input and timing | Time-indexed observations, quality flags, and synchronization uncertainty. | Shared EEG, EMG, and force indices in one authenticated file. Optical frame synchronization in two animal recording sessions. Analog latency and generalization remain open. |
| Decoder | Action estimate, calibrated uncertainty, and idle. | Model comparisons and archival eligibility audit. One held-person EEG pilot reached an outcome-support failure before fitting. |
| Independent authorization | Check request provenance, freshness, valid authorization, and an independent stop state before virtual execution. | Evaluated in explicit virtual models. Biological implementation is unestablished. |
| World state and effect | Record the changed virtual state through an independent observation path. | Virtual rules and effect semantics. An external physical effect requires a qualified measurement. |
| Feedback | Represent scene-linked visual, auditory, tactile, and proprioceptive events, timing, and validity. | Proposed interface. Prior work demonstrates specific tactile feedback in an invasive setting. General multimodal perception and noninvasive read/write remain open. [Tactile BCI study](https://doi.org/10.1126/science.abd0380) |
| Adaptation and embodiment | Track mapping version, behavioral retention, recovery, localization, and reported agency separately. | Archived motor behavior. Long-term transfer and subjective embodiment require independent observations. |

## Competing approaches

**Fixed observation** acquires a representation before the action request. It avoids the request-to-observation delay and provides a measurable baseline for a fixed communication budget.

**Request-conditioned observation** uses part of the same budget after estimating the request. In the model its value depends on the timeliness, provenance, and accuracy of that estimate and observation.

**Verified selective release** produces an action only when independent evidence meets a stated criterion. Report both selective accuracy and coverage. Shared causes of failure and copied confirmations can make an independence assumption misleading.

**Conventional feedback** uses ordinary sensory pathways with software-rendered and independently observed events. It is a functional comparator for any future neural feedback study.

## Validation order

Qualify independent clocks, inputs, and rights. Evaluate predictive components on held-out data. Compare virtual control under noise, delay, and faults. Integrated biological evaluation additionally requires external evidence for voluntary operation, modality-specific perception, independent stop behavior, and reversibility.
