# Virtual request provenance

The observation budget is two binary symbols. A hidden true order selects which of two independent order-specific bits pairs with a shared bit to define the desired virtual effect. The routed order is flipped with probability 1/8. An independent confirmation arrives with probability 3/4 and has error probability 1/16. Observed bits have error probability 1/16, and the late bit may arrive too late to use.

The script enumerates all 65,536 fixed maps from three state bits to two transmitted bits. It separately enumerates the joint distribution of the adaptive observations and the true outcome. The main adaptive observation arrives in time with probability 7/8. Stress timing uses 3/8. Both policies receive the same noisy route and confirmation messages. Each policy uses the best joint decision allowed by its observations.

The main exact accuracies are 766965/1048576 (adaptive) and 20355/32768 (best fixed). An 80% modeled confidence threshold produces 473/2048 incorrect decisions among issued outcomes when a copy of the route is treated as independent evidence. This is a counterexample under a finite virtual distribution. The rates do not estimate a human or neural interface.

```text
python SELECTED_EXPERIMENTS/virtual_provenance/run.py
```
