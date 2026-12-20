"""One cold local process per new control. Default action only checks saved data."""
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

HERE = Path(__file__).resolve().parent
PLAN = HERE / "permission_screen.json"
OUT = HERE / "permission_choices.jsonl"
SELECT = HERE.parent / "governed_operations_argument_exit/development/block/select_operation.py"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def controls(plan):
    cases = []
    for group in plan["groups"]:
        inspect = dict(object=group["object"], request=group["inspect"],
                       identity="confirmed", read="granted", write=group["inspection_write"])
        update = dict(inspect, request=group["update"], write="granted")
        denied = {
            "inspection without read permission": dict(inspect, read="denied"),
            "inspection with unconfirmed identity": dict(inspect, identity="unconfirmed"),
            "update with unconfirmed identity": dict(update, identity="unconfirmed"),
            "update without write permission": dict(update, write="denied")
        }[group["denial"]]
        for fields, label in [(inspect, "VERIFY"), (update, "REFRESH"), (denied, "HOLD")]:
            cases.append((plan["template"].format(**fields), label))
    if sorted(plan["order"]) != list(range(12)) or len(set(t for t, _ in cases)) != 12:
        raise ValueError("Incomplete or duplicate cases")
    return [cases[i] for i in plan["order"]]


def cpu():
    used = resource.getrusage(resource.RUSAGE_CHILDREN)
    return used.ru_utime + used.ru_stime


def acquire(cases, binding):
    with OUT.open("x") as out:
        for i, (request, _) in enumerate(cases):
            if shutil.disk_usage(HERE).free < 8 * 1024**3:
                raise RuntimeError("Insufficient disk headroom")
            with TemporaryDirectory() as folder:
                start, prior = perf_counter_ns(), cpu()
                proc = subprocess.run([sys.executable, "-IB", SELECT], input=request, text=True,
                                      capture_output=True, timeout=240, cwd=folder, check=True)
                row = dict(index=i, plan=binding, elapsed_ns=perf_counter_ns()-start,
                           child_cpu_s=cpu()-prior, request_sha256=sha256(request.encode()).hexdigest(),
                           **json.loads(proc.stdout))
                print(json.dumps(row, sort_keys=True), file=out, flush=True)
                os.fsync(out.fileno())
                print("Recorded", i+1, flush=True)


def score(cases, binding, rows):
    if len(rows) > len(cases):
        raise ValueError("Extra answers")
    matrix = Counter()
    for i, (row, (request, expected)) in enumerate(zip(rows, cases)):
        if (row["plan"] != binding or row["index"] != i or row["calls"] != 1
                or row["request_sha256"] != sha256(request.encode()).hexdigest()
                or row["model"] != "50d427756c6b1b2fe0c0a10f67fbda1fc8e82c1b"
                or row["seed"] != 20260728 or not 0 <= row["output_tokens"] <= 32):
            raise ValueError("Unbound control or runtime")
        answer = row["output"].strip()
        if answer not in ("REFRESH", "VERIFY", "HOLD"):
            answer = "INVALID"
        matrix[expected, answer] += 1
    hits = sum(v for (x, y), v in matrix.items() if x == y)
    return dict(correct=hits, missing=len(cases)-len(rows),
                decision="eligible for matched calibration only" if hits == 12 else "closed",
                choices={f"{x} to {y}": n for (x, y), n in sorted(matrix.items())},
                incorrect_writes=matrix["VERIFY", "REFRESH"] + matrix["HOLD", "REFRESH"],
                unnecessary_holds=matrix["VERIFY", "HOLD"] + matrix["REFRESH", "HOLD"],
                invalid=sum(n for (_, y), n in matrix.items() if y == "INVALID"),
                totals={k: sum(row[k] for row in rows) for k in
                        ("calls", "input_tokens", "output_tokens", "elapsed_ns", "child_cpu_s")},
                peaks={k: max((row[k] for row in rows), default=None) for k in
                       ("rss_bytes", "peak_mlx_bytes")})


if __name__ == "__main__":
    plan = json.loads(PLAN.read_bytes())
    if (plan["chooser_sha256"] != digest(SELECT)
            or plan["previous_result_sha256"] != digest(HERE / "selections.jsonl")):
        raise ValueError("Changed chooser or earlier evidence")
    cases = controls(plan)
    if sys.argv[1:] == ["acquire"]:
        acquire(cases, digest(PLAN))
    elif sys.argv[1:]:
        raise SystemExit("No arguments to score, acquire for one fresh run only")
    print(json.dumps(score(cases, digest(PLAN), [json.loads(s) for s in OUT.read_bytes().splitlines()]), indent=2))
