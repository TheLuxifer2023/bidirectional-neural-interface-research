import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import statistics
from urllib.request import Request, urlopen


HERE = Path(__file__).resolve().parent
MANIFEST = HERE / 'input_manifest.json'
MANIFEST_HASH = '12c5d97280fbf6754450bd5285ae1a9dd178a895b4a18287e5ef3d3efaa58fd8'
FIELDS = ['onset', 'duration', 'trial_type', 'response_time', 'trial_number', 'response_error']
LENGTH = {'rotation': 440, 'washout': 120}
HOST = 'https://raw.githubusercontent.com/OpenNeuroDatasets/ds004021/'


def sha256(body):
    return hashlib.sha256(body).hexdigest()


def check_and_parse(body, entry):
    if len(body) != entry['bytes']:
        raise ValueError('length')
    blob = hashlib.sha1()
    blob.update(f'blob {len(body)}\0'.encode())
    blob.update(body)
    if blob.hexdigest() != entry['git_blob_sha1']:
        raise ValueError('git_blob_sha1')
    rows = csv.reader(io.StringIO(body.decode('utf-8-sig')), delimiter='\t')
    if next(rows, None) != FIELDS:
        raise ValueError('unexpected_header')
    times, values, types = [], [], []
    for row in rows:
        if len(row) != len(FIELDS):
            raise ValueError('unexpected_row_width')
        try:
            onset = float(row[0])
            int(row[4])
        except ValueError:
            raise ValueError('invalid_event_key') from None
        if not math.isfinite(onset) or (times and onset <= times[-1]):
            raise ValueError('onset_order')
        times.append(onset)
        types.append(row[2].casefold())
        try:
            rt, err = float(row[3]), float(row[5])
            values.append(err if 0.1 <= rt <= 2.0 and math.isfinite(err) else None)
        except ValueError:
            values.append(None)
    if len(values) != LENGTH[entry['type']]:
        raise ValueError('trial_count')
    phase_counts = {}
    if entry['type'] == 'rotation':
        phase_counts['baseline'] = dict(Counter(types[:120]))
        phase_counts['learning'] = dict(Counter(types[120:]))
    else:
        phase_counts['washout'] = dict(Counter(types))
    return values, phase_counts


def get_file(entry, commit, input_dir):
    if input_dir is not None:
        original = input_dir / entry["path"]
        cache = input_dir / f"r{entry['rank']:02}-d{entry['day']}-{entry['type']}.tsv"
        path = original if original.is_file() else cache
        with path.open("rb") as handle:
            body = handle.read(entry["bytes"] + 1)
    else:
        request = Request(HOST + commit + "/" + entry["path"], headers={"Accept-Encoding": "identity"})
        with urlopen(request, timeout=30) as response:
            if response.status != 200 or response.headers.get("Content-Encoding", "identity") != "identity":
                raise ValueError("Unexpected upstream response")
            body = response.read(entry["bytes"] + 1)
    trials, _ = check_and_parse(body, entry)
    return (entry["rank"], entry["day"], entry["type"]), trials


def criterion(baseline, sign, early, late):
    if early is None or late is None:
        return None
    return -sign * (early - baseline) >= 5 and abs(late - baseline) <= 0.5 * abs(early - baseline)


def one_day(rotation, washout, width):
    if rotation is None:
        return dict(primary=None, control=None, primary_reason='rotation_file_unavailable',
                    control_reason='rotation_file_unavailable', valid_by_window={})
    windows = {
        'B': rotation[120-width:120], 'I': rotation[120:120+width],
        'C1': rotation[120-3*width:120-2*width], 'C2': rotation[120-2*width:120-width],
    }
    if washout is not None:
        windows.update(E=washout[:width], L=washout[-width:])
    numbers = {k: [x for x in v if x is not None] for k, v in windows.items()}
    med = {k: statistics.median(v) if len(v) >= math.ceil(0.75*width) else None
           for k, v in numbers.items()}
    out = dict(primary=None, control=None, valid_by_window={k: len(v) for k, v in numbers.items()})
    b, i = med['B'], med['I']
    if b is None or i is None or abs(i-b) < 5:
        reason = 'insufficient_baseline_or_rotation_trials' if b is None or i is None else 'direction_below_5_deg'
        return dict(out, primary_reason=reason, control_reason=reason)
    sign = 1 if i > b else -1
    if washout is None:
        out['primary_reason'] = 'washout_file_unavailable'
    else:
        out['primary'] = criterion(b, sign, med['E'], med['L'])
        if out['primary'] is None:
            out['primary_reason'] = 'insufficient_washout_trials'
    out['control'] = criterion(b, sign, med['C1'], med['C2'])
    if out['control'] is None:
        out['control_reason'] = 'insufficient_control_trials'
    out['sign'] = sign
    if med.get('E') is not None:
        out['opposite_early'] = -sign * (med['E'] - b) >= 5
    if med.get('E') is not None and med.get('L') is not None:
        out['late_halves_early'] = abs(med['L'] - b) <= 0.5 * abs(med['E'] - b)
    return out


def joint(values):
    if False in values:
        return False
    return None if None in values else True


def counts(values):
    values = list(values)
    yes, no, unknown = (values.count(k) for k in (True, False, None))
    return {'pass': yes, 'fail': no, 'unknown': unknown, 'bounds': [yes, yes+unknown], 'total': len(values)}


def widths(inputs):
    for width in (8, 16, 24):
        cohort = [[one_day(inputs.get((rank, day, 'rotation')), inputs.get((rank, day, 'washout')), width)
                   for day in range(1, 3)] for rank in range(1, 33)]
        result = {}
        for key in ('primary', 'control'):
            result[key] = {
                'joint': counts(joint([d[key] for d in person]) for person in cohort),
                'day_1': counts(person[0][key] for person in cohort),
                'day_2': counts(person[1][key] for person in cohort),
                'unknown_days_by_cause': dict(Counter(d[f'{key}_reason'] for person in cohort for d in person
                                                       if d[key] is None)),
            }
        result['days_structural'] = [
            {'window_valid_counts': {k: sum(person[day]['valid_by_window'].get(k, 0) for person in cohort)
                                     for k in ('B', 'I', 'C1', 'C2', 'E', 'L')},
             'opposite_early': counts(person[day].get('opposite_early') for person in cohort),
             'late_halves_early': counts(person[day].get('late_halves_early') for person in cohort)}
            for day in range(2)]
        yield str(width), result


def checks():
    assert joint([False, None]) is False and joint([True, None]) is None and joint([True, True]) is True
    assert criterion(1, 1, -4, -1.5) and criterion(1, -1, 6, 3.5)
    assert not criterion(1, 1, -4, -1.51) and not criterion(1, 1, -3.99, 1)
    r = [0.] * 120 + [45.] * 320
    w = [-8.] * 16 + [0.] * 88 + [-4.] * 16
    d = one_day(r, w, 16)
    assert (d['primary'], d['control']) == (True, False)
    assert one_day(r, w[:4]+[None]*12+w[16:], 16)['primary'] is None


def main():
    parser = argparse.ArgumentParser(description="Reproduce the two-day archival washout criterion.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input-dir", type=Path, help="BIDS tree or flat local event-table cache")
    source.add_argument("--download", action="store_true", help="read only the pinned public event tables")
    args = parser.parse_args()
    checks()
    manifest_raw = MANIFEST.read_bytes()
    if sha256(manifest_raw) != MANIFEST_HASH:
        raise ValueError("Manifest checksum mismatch")
    manifest = json.loads(manifest_raw)
    with ThreadPoolExecutor(max_workers=4) as workers:
        inputs = dict(workers.map(lambda entry: get_file(entry, manifest["commit"], args.input_dir),
                                  manifest["files"]))
    if len(inputs) != 128:
        raise ValueError("Expected all 128 event tables in the pinned cohort")
    summary = dict(widths(inputs))
    primary = summary["16"]
    lo, hi = primary["primary"]["joint"]["bounds"]
    control_lo, control_hi = primary["control"]["joint"]["bounds"]
    status = "SUPPORTED_IN_SCOPE" if lo >= 24 and control_hi <= 3 else (
        "REFUTED_IN_SCOPE" if hi < 24 or control_lo > 3 else "INCONCLUSIVE"
    )
    print(json.dumps({"status": status, "verified_files": len(inputs),
                      "scheduled_trials": sum(map(len, inputs.values())),
                      "usable_trials": sum(x is not None for values in inputs.values() for x in values),
                      "windows": summary}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
