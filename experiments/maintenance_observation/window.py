"""Scheduled observation of an ordinary fixture. No natural-task or model access."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
DEV = HERE.parent / "governed_operations_argument_exit/development"
sys.path.insert(0, str(DEV / "block"))
import measure
import service

TARGETS = (0, 300, 1800, 86400)
EXPECTED = (
    (["installed"], "success"),
    (["denied"], "withheld"),
    (["restored"], "blocked"),
    (["installed", "already_live"], "success"),
    (["installed", "conflict"], "success"),
)


def identities():
    return {str(p.relative_to(HERE.parent)): sha256(p.read_bytes()).hexdigest()
            for p in (HERE / "window.py", HERE / "window.md", DEV / "service.py",
                      DEV / "observation.py", DEV / "block/measure.py")}


def save(path, record):
    with path.open("x") as stream:
        print(json.dumps(record, sort_keys=True), file=stream, flush=True)
        os.fsync(stream.fileno())


def prepare(directory, i):
    directory.mkdir()
    ref = service.setup(directory, i)
    root = directory / "view"
    payload = (json.dumps(dict(bytes=(root / "source").stat().st_size, digest=ref["source"])) + "\n").encode()
    if sha256(payload).hexdigest() != ref["candidate"]:
        raise ValueError("Fixture identity changed")
    if i == 1:
        service.execute(root, "UPDATE access SET allowed=0")
    operations = [service.promotion(root, ref["source"], payload, True, i == 2)]
    if i in (3, 4):
        body = payload if i == 3 else payload + b"conflict"
        operations.append(service.promotion(root, ref["source"], body, True, False))
    return ref, operations


def valid(reading):
    t = reading["target"]
    return (t <= reading["elapsed"] <= t + 10 and t <= reading["wall"] <= t + 10
            and abs(reading["wall"] - reading["elapsed"]) <= 2)


def observe(dest, i, ref, origin, pins):
    previous = origin
    for target in TARGETS:
        worst = gap = 0
        while True:
            clocks = time.monotonic(), time.time()
            gap = max(gap, clocks[1] - previous[1])
            previous = clocks
            elapsed, wall = clocks[0] - origin[0], clocks[1] - origin[1]
            worst = max(worst, abs(wall - elapsed))
            if min(elapsed, wall) >= target or max(elapsed, wall) > target + 10:
                break
            time.sleep(min(30, target - min(wall, elapsed), target + 10.01 - max(wall, elapsed)))
        same = identities() == pins
        read = measure.clock_reading(origin, target)
        effect = "missing"
        if same and read["fresh"] and valid(read):
            try:
                effect = measure.observed(dest / str(i) / "view", ref)
            except (OSError, subprocess.SubprocessError, ValueError):
                pass
        record = dict(**read, effect=effect, unchanged=same, arm=i, max_skew=worst, max_gap=gap)
        save(dest / f"sample-{i}-{target}.json", record)
        print(i, target, effect, round(read["elapsed"], 3), round(read["wall"], 3), flush=True)


def start(dest):
    dest.mkdir(mode=0o700)
    pins = identities()
    save(dest / "start.json", dict(wall=time.time(), inputs=pins))
    with ThreadPoolExecutor(max_workers=len(EXPECTED)) as pool:
        futures = []
        for i in range(len(EXPECTED)):
            ref, operations = prepare(dest / str(i), i)
            origin = time.monotonic(), time.time()
            save(dest / f"setup-{i}.json", dict(operations=operations, wall=origin[1]))
            futures.append(pool.submit(observe, dest, i, ref, origin, pins))
        for task in futures:
            task.result()
    save(dest / "end.json", dict(wall=time.time()))


def report(dest):
    def read(name):
        f = dest / (name + ".json")
        return json.loads(f.read_bytes()) if f.is_file() else {}
    initial = read("start")
    setups = [read(f"setup-{i}") for i in range(len(EXPECTED))]
    rows = []
    matched = 0
    for i, (operations, effect) in enumerate(EXPECTED):
        for target in TARGETS:
            row = read(f"sample-{i}-{target}")
            if row:
                rows.append(row)
                matched += int(row["arm"] == i and row["target"] == target and valid(row)
                               and row["effect"] == effect and row["unchanged"] and row["fresh"])
    end = read("end")
    due = max(s.get("wall", initial["wall"]) for s in setups) + TARGETS[-1] + 20
    finished = bool(end) or time.time() > due
    ready = bool(end) and matched == 20 and initial["inputs"] == identities() and all(
        setups[i].get("operations") == ops for i, (ops, _) in enumerate(EXPECTED))
    return dict(start=initial, setups=setups, samples=rows, end=end, matched=matched,
                disposition="passed" if ready else "failed" if finished else "pending")


if __name__ == "__main__":
    action, folder = sys.argv[1:]
    path = Path(folder).resolve()
    if action == "start":
        start(path)
    elif action != "report":
        raise SystemExit("Use start or report")
    print(json.dumps(report(path), indent=2))
