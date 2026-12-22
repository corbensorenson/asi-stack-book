"""Reproduce the reviewed Chapter 34 simulations into a new, private directory."""
import argparse
import csv
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys

MANIFEST = "ceb120a000b70cf665a2aba7a0ed4c46b6c1508cb7d33b0555dcec03fd1d8831"
SCRIPT = "a2a49177561287f1834c452565154e4aa469bb73d435be2cbabf82e350e6bea8"
LIMIT = 1e-12


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def verify(source):
    manifest = source / "SHA256SUMS.txt"
    if digest(manifest) != MANIFEST:
        raise ValueError("unreviewed manifest")
    for line in manifest.read_text().splitlines():
        checksum, name = line.split("  ", 1)
        if digest(source / name) != checksum:
            raise ValueError(f"input changed: {name}")


def compare(before, after):
    peak = changed = count = 0
    with before.open(newline="") as a, after.open(newline="") as b:
        old, new = csv.reader(a), csv.reader(b)
        header = next(old)
        if next(new) != header:
            raise ValueError("column order changed")
        for count, (left, right) in enumerate(zip(old, new, strict=True), 1):
            if len(left) != len(header) or left[:3] != right[:3]:
                raise ValueError(f"identity or order at row {count}")
            for column, x, y in zip(header[3:], left[3:], right[3:], strict=True):
                if not x and not y:
                    continue
                delta = abs(float(x) - float(y))
                if not math.isfinite(delta) or delta >= LIMIT:
                    raise ValueError(f"row {count} {column}: {x} vs {y}")
                peak = max(peak, delta)
                changed += x != y
    return dict(rows=count, columns=len(header), changed_strings=changed, max_abs=peak)


def reproduce(source, target):
    verify(source)
    target.mkdir(exist_ok=False)
    target = target.resolve()
    script = target / "code/simulations.py"
    script.parent.mkdir()
    script.write_bytes((source / "code/simulations.py").read_bytes())
    if digest(script) != SCRIPT:
        raise ValueError("unreviewed simulation")
    report = dict(script=SCRIPT, manifest=MANIFEST, base_seed=20260814,
                  python=sys.version, platform=platform.platform(), absolute_limit=LIMIT,
                  packages={n: importlib.metadata.version(n) for n in
                            ("numpy", "scipy", "pandas", "scikit-learn", "matplotlib")})
    # The supplied run_log.txt is captured stdout. Keep backend warnings separate.
    (target / "data").mkdir()
    with (target / "data/run_log.txt").open("x") as log, (target / "stderr.log").open("x") as err:
        subprocess.run([sys.executable, "-IB", str(script)], check=True, cwd=target,
                       stdout=log, stderr=err,
                       env=dict(os.environ, MPLBACKEND="Agg", MPLCONFIGDIR=str(target / "mpl")))
    verify(source)
    for directory in ("data", "figures"):
        expected = {p.name for p in (source / directory).iterdir() if not p.name.startswith(".")}
        if {p.name for p in (target / directory).iterdir()} != expected:
            raise ValueError(f"output set changed: {directory}")
    report["data"] = data = {}
    for path in sorted((target / "data").iterdir()):
        original = source / "data" / path.name
        row = data[path.name] = dict(source=digest(original), reproduced=digest(path))
        if path.name.startswith("experiment_"):
            row.update(compare(original, path))
        elif row["source"] != row["reproduced"]:
            raise ValueError(f"summary changed: {path.name}")
    (target / "comparison.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    print(json.dumps(reproduce(**vars(parser.parse_args())), indent=2))
