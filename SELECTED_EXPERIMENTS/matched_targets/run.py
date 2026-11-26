"""Retrospective matching of archived virtual pointer errors by target."""

import argparse
from collections import Counter, defaultdict
import csv
from hashlib import md5, sha256
import io
from itertools import combinations, islice
import json
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np


SOURCE_SHA256 = "90de0e73578e36675f99da82df8c096f7695082a158b83ebd33fc61bdfa1ee3c"
SOURCE = "https://api-depositonce.tu-berlin.de/server/api/core/bitstreams/0bda5662-dae1-4725-8e66-b04084390a9c/content"
SIZE = 14132
MD5 = "4527d3f068001c01d1c5555710b9b3cc"
GROUPS = ("Control", "Misinformation", "Arrow")
BASELINE = ["left", "bottom", "top-right", "top", "bottom", "bottom", "top", "bottom-right", "bottom-left", "middle"]
POST = [
    "bottom-right", "top-right", "bottom", "middle", "top-right", "right", "bottom-right", "bottom", "middle",
    "bottom", "bottom", "right", "middle", "bottom", "bottom-left", "top-right", "bottom-right", "left", "bottom-left",
    "top-left", "bottom-right", "top", "top", "bottom", "left", "bottom-right", "right", "right", "top", "left",
]
BASE_KEYS = [f"B{i}" for i in range(31, 41)]
POST_KEYS = [f"D{i}" for i in range(1, 31)]
FIELDS = {"Group", "Baseline", "Magnitude", "Persistence", *BASE_KEYS, *POST_KEYS}
SEED = 56601


def matched(before, after, recode):
    base = defaultdict(list)
    for key, value in zip(BASELINE, before):
        base[recode(key)].append(value)
    centers = {key: np.mean(values) for key, values in base.items()}
    residuals = [(recode(key), abs(value - centers[recode(key)])) if recode(key) in centers else (None, None)
                 for key, value in zip(POST, after)]
    return residuals


def mean_positions(items, positions=None):
    grouped = defaultdict(list)
    for key, score in items:
        if key is not None and (positions is None or key in positions):
            grouped[key].append(score)
    if positions is not None:
        assert set(grouped) == set(positions)
    return float(np.mean([np.mean(v) for v in grouped.values()]))


def horizontal(position):
    if position.endswith("left"):
        return "left"
    if position.endswith("right"):
        return "right"
    return "center"


def identity(position):
    return position


def parse(raw):
    try:
        decoded = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        decoded = raw.decode("cp1252")
    lines = io.StringIO(decoded, newline="")
    hint = lines.readline()
    lines.seek(0)
    dialect = csv.Sniffer().sniff(hint, delimiters=",;\t")
    reader = csv.reader(lines, dialect=dialect)
    header = [name.strip() for name in next(reader)]
    if not FIELDS <= set(header) or len(header) != len(set(header)):
        raise ValueError("Unexpected archived table fields")
    indexes = {name: header.index(name) for name in FIELDS}
    data = {g: [] for g in GROUPS}
    discrepancies = defaultdict(list)
    for row in reader:
        if not row or not any(row):
            continue
        if len(row) != len(header):
            raise ValueError("Unexpected archived table width")
        group = row[indexes["Group"]].strip().casefold()
        group = next((g for g in GROUPS if g.casefold() == group), None)
        if group is None:
            raise ValueError("Unexpected archived group")
        v = {key: float(row[indexes[key]].strip().replace(",", ".")) for key in FIELDS - {"Group"}}
        if not np.isfinite(list(v.values())).all():
            raise ValueError("Nonfinite authorized measurement")
        before = [v[key] for key in BASE_KEYS]
        after = [v[key] for key in POST_KEYS]
        combined = np.mean(before)
        persistence = np.mean(np.abs(np.array(after[1:]) - combined))
        reference = {"Baseline": combined, "Magnitude": after[0] - combined, "Persistence": persistence}
        for name, value in reference.items():
            discrepancies[name].append(abs(value - v[name]))
        residuals = matched(before, after, identity)
        common = {"bottom", "bottom-right"}
        data[group].append({
            "global_persistence": float(persistence),
            "matched_exact": mean_positions(residuals[1:], set(BASELINE)),
            "matched_horizontal": mean_positions(matched(before, after, horizontal)[1:], {"left", "center", "right"}),
            "paired_position_early_minus_late": mean_positions(residuals[1:10], common) - mean_positions(residuals[20:30], common),
        })
    if any(len(group) != 10 for group in data.values()):
        raise ValueError("Unexpected sample size")
    return data, {key: float(max(values)) for key, values in discrepancies.items()}


def difference(left, right):
    return float(np.mean(left) - np.mean(right))


def permutation(left, right):
    pool = np.array([*left, *right])
    count = len(left)
    all_sets = combinations(range(len(pool)), count)
    observed = abs(difference(left, right))
    total = extreme = 0
    center = float(pool.sum())
    while batch := tuple(islice(all_sets, 2048)):
        selected = pool[np.array(batch)].sum(axis=1)
        contrasts = selected / count - (center - selected) / len(right)
        extreme += int(np.count_nonzero(np.abs(contrasts) >= observed - 1e-12))
        total += len(batch)
    return extreme, total


def report_stats(data):
    result = {}
    rng = np.random.default_rng(SEED)
    for name in data["Control"][0]:
        left = np.array([r[name] for r in data["Control"]])
        right = np.array([r[name] for r in data["Misinformation"]])
        array = left[rng.integers(0, len(left), (20000, len(left)))].mean(axis=1)
        array -= right[rng.integers(0, len(right), (20000, len(right)))].mean(axis=1)
        low, high = np.quantile(array, [.025, .975]).tolist()
        result[name] = {
            "group_means_cm": {g: float(np.mean([record[name] for record in group])) for g, group in data.items()},
            "control_minus_misinformation_cm": difference(left, right),
            "percentile_95": [low, high],
        }
        if name == "matched_exact":
            extreme, total = permutation(left, right)
            assert (extreme, total) == permutation(right, left)
            assert total == 184756
            result[name].update(permutation_extreme=extreme, permutation_total=total,
                                permutation_p=extreme / total, permutations_sign_symmetric=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path, help="original 14,132-byte DepositOnce CSV")
    source.add_argument("--download", action="store_true", help="read the authorized upstream CSV into memory")
    args = parser.parse_args()
    if args.input is not None:
        with args.input.open("rb") as stream:
            raw = stream.read(SIZE + 1)
    else:
        req = Request(SOURCE, headers={"Accept-Encoding": "identity"})
        with urlopen(req, timeout=30) as stream:
            if stream.status != 200:
                raise ValueError("Expected the original public source object")
            raw = stream.read(SIZE + 1)
    if (len(raw) != SIZE or sha256(raw).hexdigest() != SOURCE_SHA256
            or md5(raw, usedforsecurity=False).hexdigest() != MD5):
        raise ValueError("Source checksum or length mismatch")
    data, discrepancies = parse(raw)
    del raw
    if any(value > 0.02 for value in discrepancies.values()):
        raise ValueError("Mismatch with published metrics")
    metrics = report_stats(data)
    primary = metrics["matched_exact"]
    low, high = primary["percentile_95"]
    status = "SUPPORTED_IN_SCOPE" if low > 0 and primary["permutation_p"] <= .05 else (
        "REFUTED_IN_SCOPE" if high <= 0 else "INCONCLUSIVE"
    )
    result = {
        "status": status, "source_sha256": SOURCE_SHA256,
        "sample_sizes": {key: len(value) for key, value in data.items()},
        "matching_counts": dict(Counter(key for key in POST[1:] if key in set(BASELINE))),
        "published_max_discrepancies_cm": discrepancies, "metrics": metrics, "bootstrap_seed": SEED,
        "numpy": np.__version__,
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
