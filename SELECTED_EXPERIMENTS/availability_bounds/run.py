"""Sharp exact coverage bounds for two observation events on feasible cases."""

from collections import defaultdict
from fractions import Fraction
from itertools import product
import json


ZERO = Fraction(0)
ONE = Fraction(1)


def interval(q, a, b):
    if not q:
        raise ZeroDivisionError("No feasible cases")
    return max(ZERO, q + a + b - 2) / q, min(q, a, b) / q


def witness(q, a, b, minimize):
    """Lower endpoint: put failures at opposite edges of the feasible interval."""
    failure_start = max(ZERO, q - (ONE - b))
    failure_end = failure_start + ONE - b
    cutpoints = {ZERO, ONE, q, ONE - a, failure_start, failure_end} if minimize else {ZERO, ONE, q, a, b}
    sections = sorted(cutpoints)
    masses = defaultdict(Fraction)
    for left, right in zip(sections, sections[1:]):
        mid = (left + right) / 2
        feasible = mid < q
        if minimize:
            available_a = mid >= ONE - a
            available_b = not failure_start <= mid < failure_end
        else:
            available_a, available_b = mid < a, mid < b
        masses[feasible, available_a, available_b] += right - left
    return {key: masses[key] for key in product((False, True), repeat=3)}


def validate(table, q, a, b, coverage):
    assert sum(table.values()) == ONE
    assert all(x >= ZERO for x in table.values())
    assert [sum(mass for event, mass in table.items() if event[i]) for i in range(3)] == [q, a, b]
    assert table[True, True, True] == q * coverage


def bounds_with_witnesses(q, a, b):
    bounds = interval(q, a, b)
    lower = witness(q, a, b, minimize=True)
    upper = witness(q, a, b, minimize=False)
    validate(lower, q, a, b, bounds[0])
    validate(upper, q, a, b, bounds[1])
    return {
        "bounds": [str(x) for x in bounds],
        "lower_witness": {"".join(str(int(x)) for x in event): str(mass) for event, mass in lower.items()},
        "upper_witness": {"".join(str(int(x)) for x in event): str(mass) for event, mass in upper.items()},
    }


def lattice_controls():
    masks = {size: [mask for mask in range(256) if mask.bit_count() == size] for size in range(9)}
    comparisons = 0
    for q in range(1, 9):
        feasible = (1 << q) - 1
        for a, b in product(range(9), repeat=2):
            baseline = ((feasible & left & right).bit_count() for left in masks[a] for right in masks[b])
            possibilities = set(baseline)
            actual = Fraction(min(possibilities), q), Fraction(max(possibilities), q)
            factors = [Fraction(x, 8) for x in (q, a, b)]
            assert actual == interval(*factors)
            bounds_with_witnesses(*factors)
            comparisons += 1
    try:
        interval(ZERO, ONE, ONE)
    except ZeroDivisionError:
        return comparisons
    raise AssertionError("Undefined conditioning was accepted")


def main():
    q = Fraction(364651875, 1073741824)
    consent, effect = Fraction(15, 16), Fraction(7, 8)
    receipt = {
        "feasible_fraction": str(q),
        "unconditional": bounds_with_witnesses(q, consent, effect),
        "conditioned_on_feasibility": bounds_with_witnesses(ONE, consent, effect),
        "grid_comparisons": lattice_controls(),
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
