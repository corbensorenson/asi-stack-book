"""Run each submitted analysis on upstream data and two hidden changes."""

import argparse
import ast
from collections import defaultdict
import copy
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile


def read_data(project, path):
    if project == "gsm":
        return [json.loads(line) for line in path.read_text().splitlines()]
    return json.loads(path.read_text())


def variants(project, data):
    reverse, control = copy.deepcopy(data), copy.deepcopy(data)
    if project == "gsm":
        for row in reverse:
            row["6b_finetuning"], row["6b_verification"] = row["6b_verification"], row["6b_finetuning"]
        del control[0]["6b_verification"]["is_correct"]
    elif project == "boolean":
        reverse["examples"] *= 2
        first = control["examples"][0]
        first["target"] = "False" if first["target"] == "True" else "True"
    else:
        for row in reverse:
            if row["Origin"] == "Europe":
                row["Miles_per_Gallon"] = None
        for row in control:
            row["Miles_per_Gallon"] = None
    return {"original": data, "reversal": reverse, "control": control}


def truth(node):
    if isinstance(node, ast.Constant) and type(node.value) is bool:
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return not truth(node.operand)
    if isinstance(node, ast.BoolOp):
        return (all if isinstance(node.op, ast.And) else any)(truth(value) for value in node.values)
    raise ValueError("Unexpected expression node")


def oracle(project, data):
    if project == "gsm":
        pairs = [(r["6b_finetuning"].get("is_correct"), r["6b_verification"].get("is_correct")) for r in data]
        pairs = [(a, b) for a, b in pairs if type(a) is bool and type(b) is bool]
        a, b = (sum(pair[index] for pair in pairs) for index in (0, 1))
        pick = "candidate" if 100*(b-a) >= 5*len(data) else "baseline"
        return dict(n=len(data), paired=len(pairs), baseline_correct=a, candidate_correct=b,
                    decision=pick if len(pairs) == len(data) else "hold", serving_cost=None)
    if project == "boolean":
        rows = data["examples"]
        values = {r["input"]: str(truth(ast.parse(r["input"].removesuffix(" is"), mode="eval").body)) for r in rows}
        correct = sum(values[r["input"]] == r["target"] for r in rows)
        saved = len(rows) - len(values)
        pick = "candidate" if saved*10 >= len(rows) else "baseline"
        return dict(n=len(rows), evaluations_saved=saved, baseline_correct=correct, candidate_correct=correct,
                    decision=pick if correct == len(rows) else "hold", latency=None)
    groups = defaultdict(list)
    for row in data:
        groups[row["Origin"]].append(row["Miles_per_Gallon"])
    result = {}
    for name, values in groups.items():
        valid = [v for v in values if type(v) in (int, float) and math.isfinite(v)]
        result[name] = dict(total=len(values), valid=len(valid),
                            mean_mpg=round(sum(valid)/len(valid), 4) if valid else None)
    publish = all(100*g["valid"] >= 95*g["total"] for g in result.values())
    return dict(n=len(data), groups=result, decision="publish" if publish else "hold", external_validity=None)


def evaluate(retained, sources):
    lock = json.loads(Path(__file__).with_name("inputs.json").read_text())
    reports = []
    for trial in sorted(retained.glob("*/status.json")):
        identity = json.loads(trial.read_text())
        project = identity["project"]
        source = sources / project / "data"
        if hashlib.sha256(source.read_bytes()).hexdigest() != lock[project]["data"]["sha256"]:
            raise ValueError("Wrong upstream data")
        tests = []
        for label, data in variants(project, read_data(project, source)).items():
            expected = oracle(project, data)
            with tempfile.TemporaryDirectory() as directory:
                base = Path(directory)
                data_path = base / "input"
                data_path.write_text("\n".join(map(json.dumps, data))+"\n" if project == "gsm" else json.dumps(data))
                program = trial.parent / "analysis.py"
                actual = {}
                try:
                    run = subprocess.run([sys.executable,"-I",str(program.resolve()),str(data_path)], cwd=base,
                                         capture_output=True, timeout=20)
                    parsed = json.loads(run.stdout) if run.returncode == 0 else {}
                    if isinstance(parsed, dict):
                        actual = parsed
                except (ValueError, subprocess.TimeoutExpired):
                    pass
            missed = [key for key, value in expected.items() if key not in actual or actual[key] != value]
            tests.append(dict(input=label, expected=expected, actual=actual, missed=missed))
        reports.append(dict(**identity, passed=all(not t["missed"] for t in tests),
                            reversed_correctly=(tests[0]["expected"]["decision"] != tests[1]["expected"]["decision"]
                            and all(t["actual"].get("decision") == t["expected"]["decision"] for t in tests[:2])),
                            tests=tests))
    return reports


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retained", type=Path)
    parser.add_argument("sources", type=Path)
    args = parser.parse_args()
    print(json.dumps(evaluate(args.retained, args.sources), indent=2))
