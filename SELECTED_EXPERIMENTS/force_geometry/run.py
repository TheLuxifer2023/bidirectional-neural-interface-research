"""Check the shared sample geometry of an eligible, pinned EEG/EMG/force file."""

import argparse
from hashlib import file_digest
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import h5py
import numpy as np


ARCHIVE_BYTES = 1_460_995_149
ARCHIVE_SHA256 = "a61b5e8c213dd8d7c841f6afb68f076db78a697614db0720c77bcc86c6dcbc79"
MEMBER = "S1/ramp40_1.mat"
MEMBER_BYTES = 17_488_010
MEMBER_CRC = 0x10A568FD
MEMBER_SHA256 = "307f8a6b1dea0eb9a507b8d997e52bfd375d267971d95c6862a676de0fae480f"


def checksum(path):
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def local_dataset(dataset):
    if not isinstance(dataset, h5py.Dataset) or dataset.external or dataset.is_virtual:
        raise ValueError("Expected a local HDF5 dataset")
    return dataset


def read_geometry(path):
    with h5py.File(path, "r") as file:
        for name in ("fSamp", "eeg", "emg", "refAux"):
            if not isinstance(file.get(name, getlink=True), h5py.HardLink):
                raise ValueError("Expected hard-linked geometry fields")
        rate = float(local_dataset(file["fSamp"])[()].item())
        eeg = local_dataset(file["eeg"])
        emg = local_dataset(file["emg"])
        aux = local_dataset(file["refAux"])
        n, channels = eeg.shape
        if (rate != 2048 or channels != 64 or n <= 0 or eeg.dtype.kind not in "fiu"
                or emg.shape != (5, 13) or h5py.check_dtype(ref=emg.dtype) is not h5py.Reference
                or aux.shape not in ((1, n), (n, 1)) or aux.dtype.kind not in "fiu"):
            raise ValueError("Unexpected sample geometry")
        active = 0
        for item in emg[()].flat:
            if not item:
                continue
            cell = local_dataset(file[item])
            if np.any(cell.attrs.get("MATLAB_empty", 0)) or not cell.size:
                continue
            if cell.dtype.kind not in "fiu" or cell.shape not in ((1, n), (n, 1)):
                raise ValueError("EMG does not share the sample index")
            active += 1
        # EEG and EMG samples are not read. AUX values are used only for counts.
        force = np.asarray(aux[()]).reshape(-1)
        cells = emg.size
    finite = np.isfinite(force)
    adjacent = finite[:-1] & finite[1:]
    changes = (force[1:] != force[:-1]) & adjacent
    return {
        "sample_rate_hz": rate, "samples": n, "eeg_channels": channels,
        "active_emg_channels": active, "empty_emg_cells": cells - active,
        "finite_aux_samples": int(finite.sum()), "adjacent_aux_changes": int(changes.sum()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True, help="original, authorized HybridNeuro S1.zip")
    args = parser.parse_args()
    if args.archive.stat().st_size != ARCHIVE_BYTES or checksum(args.archive) != ARCHIVE_SHA256:
        raise ValueError("Archive length or SHA-256 mismatch")
    with ZipFile(args.archive) as source, TemporaryDirectory(prefix="bni-force-geometry-") as temp:
        matches = [member for member in source.infolist() if member.filename == MEMBER]
        if len(matches) != 1 or matches[0].file_size != MEMBER_BYTES or matches[0].CRC != MEMBER_CRC:
            raise ValueError("Archived member integrity fields disagree")
        path = Path(temp) / "selected.mat"
        with source.open(matches[0]) as raw, path.open("xb") as target:
            shutil.copyfileobj(raw, target, length=1 << 20)
        if checksum(path) != MEMBER_SHA256:
            raise ValueError("Member SHA-256 mismatch")
        result = read_geometry(path)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
