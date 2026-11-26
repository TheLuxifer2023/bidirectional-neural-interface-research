"""Exact virtual action selection when the intended order is hidden."""

from collections import defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction as F
from itertools import product
import json
from math import lcm

import numpy as np


CALLS = (0, 1)
STATES = tuple(product(CALLS, repeat=3))


@dataclass(frozen=True)
class Scenario:
    route_flip: F = F(1, 8)
    confirm_flip: F = F(1, 16)
    confirmation: F = F(3, 4)
    sensor_flip: F = F(1, 16)
    timely: F = F(7, 8)
    duplicate: bool = False


def posterior_order_messages(case):
    """Joint mass of the intended order and the two observable messages."""
    messages = defaultdict(lambda: [F(0), F(0)])
    for intended, routed in product(CALLS, repeat=2):
        route_mass = (case.route_flip if intended != routed else 1 - case.route_flip) / 2
        confirms = {routed: F(1)} if case.duplicate else {
            intended: 1 - case.confirm_flip,
            1 - intended: case.confirm_flip,
        }
        messages[routed, -1][intended] += route_mass * (1 - case.confirmation)
        for confirmation, weight in confirms.items():
            messages[routed, confirmation][intended] += route_mass * weight * case.confirmation
    assert sum(sum(weights) for weights in messages.values()) == 1
    return {key: tuple(weights) for key, weights in messages.items() if sum(weights)}


SYMBOLS = tuple(product(CALLS, repeat=2))
CODES = 4 ** len(STATES)


def pair_labels(state, order):
    common, old, new = state
    return 2 * common + (old, new)[order]


def channel(flip):
    scale = flip.denominator ** 2
    values = np.empty((4, 4), dtype=np.int32)
    for sent_index, sent in enumerate(SYMBOLS):
        for got_index, got in enumerate(SYMBOLS):
            differences = sum(s != g for s, g in zip(sent, got))
            values[sent_index, got_index] = int((1 - flip) ** (2 - differences) * flip ** differences * scale)
    assert np.all(values.sum(axis=1) == scale)
    return values, scale


def fixed_optimum(case):
    noise, channel_scale = channel(case.sensor_flip)
    labels = np.array([[pair_labels(s, order) for s in STATES] for order in CALLS])
    masks = (labels[:, None, :] == np.arange(4)[None, :, None]).astype(np.int64)
    weights = list(posterior_order_messages(case).values())
    scale = lcm(*(p.denominator for row in weights for p in row))
    scaled_weights = np.array([[int(p * scale) for p in row] for row in weights], dtype=np.int64)
    offsets = 2 * np.arange(len(STATES))
    maximum, witness, optimal_count = -1, None, 0
    for start in range(0, CODES, 1024):
        indices = np.arange(start, min(start + 1024, CODES))
        codes = (indices[:, None] >> offsets) & 3
        probability = np.einsum("nsm,ots->notm", noise[codes], masks)
        rewards = np.zeros(len(codes), dtype=np.int64)
        for order_weights in scaled_weights:
            rewards += (probability * order_weights[None, :, None, None]).max(axis=(1, 2)).sum(axis=1)
        current = int(rewards.max())
        if current < maximum:
            continue
        num = int(np.count_nonzero(rewards == current))
        if current > maximum:
            maximum = current
            witness = codes[int(rewards.argmax())].tolist()
            optimal_count = num
        else:
            optimal_count += num
    return F(maximum, len(STATES) * channel_scale * scale), witness, optimal_count


def adaptive_masses(case):
    worlds = defaultdict(lambda: defaultdict(F))
    for (route, confirm), order_weights in posterior_order_messages(case).items():
        for state, intended, early_bit in product(STATES, CALLS, CALLS):
            common, old, new = state
            early = 1 - case.sensor_flip if early_bit == common else case.sensor_flip
            mass = order_weights[intended] * early / len(STATES)
            label = (intended, common, (old, new)[intended])
            routed_value = (old, new)[route]
            assert label[-1] == state[intended + 1] and routed_value == state[route + 1]
            outcomes = {
                -1: 1 - case.timely,
                routed_value: case.timely * (1 - case.sensor_flip),
                1 - routed_value: case.timely * case.sensor_flip,
            }
            for late_bit, factor in outcomes.items():
                if mass * factor:
                    worlds[route, confirm, early_bit, late_bit][label] += mass * factor
    assert sum(sum(bits.values()) for bits in worlds.values()) == 1
    return worlds


def evaluation(true_case, fit_case):
    actual = adaptive_masses(true_case)
    predicted = adaptive_masses(fit_case)
    assert set(actual) <= set(predicted)
    totals = dict.fromkeys(("forced_correct", "coverage", "guarded_correct", "guarded_wrong_order"), F(0))
    for observation, truth in actual.items():
        modeled = predicted[observation]
        estimate = max(sorted(modeled), key=modeled.get)
        confidence = modeled[estimate] / sum(modeled.values())
        success_mass = truth.get(estimate, F(0))
        totals["forced_correct"] += success_mass
        if confidence >= F(4, 5):
            prediction_mass = sum(truth.values())
            totals["coverage"] += prediction_mass
            totals["guarded_correct"] += success_mass
            totals["guarded_wrong_order"] += sum(mass for target, mass in truth.items() if target[0] != estimate[0])
    totals["guarded_wrong"] = totals["coverage"] - totals["guarded_correct"]
    totals["wrong_among_release"] = totals["guarded_wrong"] / totals["coverage"] if totals["coverage"] else None
    return totals


def main():
    base = Scenario()
    routes = {
        "main": base,
        "late_stress": replace(base, timely=F(3, 8)),
        "no_independent_confirm": replace(base, confirmation=F(0)),
        "no_request_information": replace(base, route_flip=F(1, 2), confirmation=F(0)),
        "ideal": Scenario(route_flip=F(0), confirmation=F(0), sensor_flip=F(0), timely=F(1)),
        "duplicate_correctly_modeled": replace(base, duplicate=True),
        "duplicate_false_independence": replace(base, duplicate=True),
    }
    fixed_cache = {}
    cases = {}
    for name, actual in routes.items():
        # All static encoders share the same two request messages as the adaptive scheme.
        appearance = replace(actual, timely=F(1))
        if appearance not in fixed_cache:
            fixed_cache[appearance] = fixed_optimum(appearance)
        fixed, encoder, ties = fixed_cache[appearance]
        assumed = base if name == "duplicate_false_independence" else actual
        score = evaluation(actual, assumed)
        gain = score["forced_correct"] - fixed
        cases[name] = {
            "optimal_fixed": str(fixed), "optimal_fixed_encoder": encoder, "fixed_optimal_count": ties,
            "gain": str(gain), **{key: str(amount) if amount is not None else None for key, amount in score.items()},
        }
    controls = {
        "complete_fixed_search": CODES == 65536,
        "ideal_correctness_and_known_bound": cases["ideal"]["forced_correct"] == "1" and cases["ideal"]["optimal_fixed"] == "3/4",
        "no_information_upper_bound": all(F(cases["no_request_information"][key]) <= F(1, 2)
                                          for key in ("forced_correct", "optimal_fixed")),
        "no_information_empty_guard": F(cases["no_request_information"].get("coverage", "0")) == 0,
        "duplicate_does_not_change_correctly_modeled_accuracy": cases["duplicate_correctly_modeled"]["forced_correct"] ==
            cases["no_independent_confirm"]["forced_correct"],
        "flag_inverts_symmetrically": all(prob == posterior_order_messages(base)[1 - r, 1 - c if c >= 0 else -1][::-1]
                                         for (r, c), prob in posterior_order_messages(base).items()),
    }
    assert all(controls.values()), controls
    status = "SUPPORTED_IN_SCOPE" if F(cases["main"]["gain"]) >= F(1, 20) and F(cases["late_stress"]["gain"]) <= 0 else "REFUTED_IN_SCOPE"
    print(json.dumps({"status": status, "encoders_per_condition": CODES,
                      "controls": controls, "cases": cases}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
