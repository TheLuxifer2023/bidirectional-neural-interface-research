"""Run the self-contained experiments and verify their published outputs."""

import json
from pathlib import Path
import subprocess
import sys


EXPERIMENTS = Path(__file__).resolve().parent

EXPECTED = {
    "availability_bounds": {
        "feasible_fraction": "364651875/1073741824",
        "grid_comparisons": 648,
        "unconditional": {"bounds": ["54441761/121550625", "1"]},
        "conditioned_on_feasibility": {"bounds": ["13/16", "7/8"]},
    },
    "virtual_provenance": {
        "status": "SUPPORTED_IN_SCOPE",
        "encoders_per_condition": 65_536,
        "controls": {
            "complete_fixed_search": True,
            "duplicate_does_not_change_correctly_modeled_accuracy": True,
            "flag_inverts_symmetrically": True,
            "ideal_correctness_and_known_bound": True,
            "no_information_empty_guard": True,
            "no_information_upper_bound": True,
        },
        "cases": {
            "main": {
                "forced_correct": "766965/1048576",
                "optimal_fixed": "20355/32768",
                "coverage": "1113/2048",
            },
            "late_stress": {
                "forced_correct": "587625/1048576",
                "gain": "-63735/1048576",
            },
            "duplicate_false_independence": {
                "coverage": "21/32",
                "wrong_among_release": "473/2048",
            },
            "duplicate_correctly_modeled": {
                "coverage": "0",
                "wrong_among_release": None,
            },
        },
    },
}


def verify(actual, expected, field):
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            raise ValueError(f"{field}: expected a JSON object")
        for key, value in expected.items():
            if key not in actual:
                raise ValueError(f"{field}.{key}: missing from result")
            verify(actual[key], value, f"{field}.{key}")
    elif type(actual) is not type(expected) or actual != expected:
        raise ValueError(f"{field}: expected {expected!r}, got {actual!r}")


def main():
    for experiment, expected in EXPECTED.items():
        result = subprocess.run(
            [sys.executable, "-B", str(EXPERIMENTS / experiment / "run.py")],
            check=True,
            stdout=subprocess.PIPE,
            encoding="utf-8",
        )
        verify(json.loads(result.stdout), expected, experiment)
        print(f"{experiment}: exact checks passed")


if __name__ == "__main__":
    main()
