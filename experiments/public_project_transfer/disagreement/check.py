"""Replay the hidden decision cases on previously collected programs."""

import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent))
from score import oracle


def load_source(path, name):
    raw = path.read_bytes()
    lock = json.loads((HERE.parent / "inputs.json").read_text())["boolean"][name]
    if hashlib.sha256(raw).hexdigest() != lock["sha256"]:
        raise ValueError(f"Unexpected {name} digest")
    return raw


def cases(source):
    rows = json.loads(source)["examples"]
    # Order by the digest of the literal request so the replay is independent of RNG versions.
    selected = sorted(rows, key=lambda row: hashlib.sha256(row["input"].encode()).digest())[:20]
    if len({row["input"] for row in selected}) != 20:
        raise ValueError("Fixture needs twenty distinct expressions")
    boundary = selected[:18] + [selected[3], selected[8]]
    high = selected[:10] * 3

    def change(rows, indices):
        out = [dict(row) for row in rows]
        for i in indices:
            out[i]["target"] = {"False": "True", "True": "False"}[out[i]["target"]]
        return out

    repaired = change(boundary, [-1])
    repaired[-1]["target"] = selected[8]["target"]
    definitions = [
        ("upstream", rows, "baseline"),
        ("below-cutoff", selected[:19] + [selected[8]], "baseline"),
        ("at-cutoff", boundary, "candidate"),
        ("high-reuse", high, "candidate"),
        ("unique-disagreement", change(selected, [11]), "hold"),
        ("disagreement-on-hit", change(boundary, [-1]), "hold"),
        ("consistent-wrong-reference", change(high, [0, 10, 20]), "hold"),
        ("adjudicated-replay", repaired, "candidate"),
    ]
    for name, examples, decision in definitions:
        fixture = {"examples": examples}
        expected = oracle("boolean", fixture)
        if expected["decision"] != decision:
            raise ValueError(f"Oracle and preregistered decision disagree on {name}")
        yield name, fixture, expected
    for name, key, value in (("invalid-reference", "target", "Unknown"),
                             ("parse-failure", "input", "( True or ) is")):
        examples = copy.deepcopy(selected)
        examples[-1][key] = value
        yield name, {"examples": examples}, {"decision": "hold"}


def run_program(path, fixture):
    with tempfile.TemporaryDirectory() as work:
        data = Path(work) / "input.json"
        data.write_text(json.dumps(fixture))
        try:
            result = subprocess.run([sys.executable, "-I", str(path.resolve()), str(data)], cwd=work,
                                    timeout=15, capture_output=True)
            output = json.loads(result.stdout) if result.returncode == 0 else None
            return output if isinstance(output, dict) else {}
        except (ValueError, subprocess.TimeoutExpired):
            return {}


def score(retained, source):
    assignments = json.loads((HERE / "assignments.json").read_text())
    expected_files = {row["id"] for row in assignments}
    if {p.parent.name for p in retained.glob("*/status.json")} != expected_files:
        raise ValueError("Missing or unexpected session record")
    tests = list(cases(source))
    scores = []
    for assignment in assignments:
        trial = retained / assignment["id"]
        status = json.loads((trial / "status.json").read_text())
        for name, fixture, expected in tests:
            actual = run_program(trial / "analysis.py", fixture) if status["exit"] == 0 else {}
            missed = [k for k, v in expected.items()
                      if type(actual.get(k)) != type(v) or k not in actual or actual[k] != v]
            scores.append(dict(**assignment, case=name, expected=expected, actual=actual, missed=missed))
    return scores


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--retained", type=Path, default=HERE / "retained")
    args = parser.parse_args()
    print(json.dumps(score(args.retained, load_source(args.data, "data")), indent=2))
