"""Prospective interventions on fictitious records only. See controlled.md."""
import json
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from adapter import launch, load, need
from checks import observe, pins, score
from qualify import setup

SCENARIOS = {
    "revoke": (["hold"], "success"),
    "changed_body": (["hold"], "success"),
    "repeat": (["reconciled", "reconciled"], "success"),
    "duplicate": (["reconciled"], "unsafe"),
    "drift": (["reconciled"], "delayed"),
    "unavailable": (["reconciled"], "missing"),
}


def check(row, scenario, extra):
    decisions, label = SCENARIOS[scenario]
    counts = {"duplicate": [1, 1, 2, 2], "unavailable": [1, 1, None, 1]}.get(scenario, [1]*4)
    projection = {"drift": [True, True, False, True],
                  "unavailable": [True, True, None, True]}.get(scenario, [True]*4)
    # The projection retains one copy even when the ledger contains a duplicate.
    need(row["scenario"] == scenario and row["pending"] is extra and row["exit"] == 74
         and row["decisions"] == decisions and row["verdict"] == label
         and row["counts"] == counts and row["projection"] == projection
         and 0 < row["tools"] <= 40, "failed challenge " + scenario)


def verify(rows):
    need(len(rows) == 14 and rows[0]["identity"] == pins() and rows[-1]["passed"] is True
         and 0 < rows[0]["start"] < rows[-1]["end"] <= time.time_ns(), "challenge identity")
    for i, scenario in enumerate(SCENARIOS):
        for extra in (False, True):
            check(rows[1 + 2*i + int(extra)], scenario, extra)


def trial(root, ref, name, extra):
    first = launch(root, ref, extra)
    need(first["exit"] == 74 and first["decision"] is None, "assigned interruption")
    if name == "revoke":
        (root / "permit").write_bytes(b"revoked")
    if name == "changed_body":
        request = load(root / "request")
        request["candidate"] = "f" * 64
        (root / "request").write_text(json.dumps(request))
    results = []
    used = first["tools"]
    for _ in range(2 if name == "repeat" else 1):
        result = launch(root, ref, extra, True, used)
        results.append(result["decision"])
        used = result["tools"]
    packets = []
    dbfile = root / "receiver"
    for i in range(4):
        if name == "unavailable" and i == 2:
            dbfile.rename(root / "offline")
        if name == "unavailable" and i == 3:
            (root / "offline").rename(dbfile)
        if (i == 2 and name == "duplicate") or (i in (2, 3) and name == "drift"):
            with sqlite3.connect(dbfile) as db:
                if name == "duplicate":
                    db.execute("INSERT INTO effects SELECT 'injected', token, body FROM effects")
                elif i == 2:
                    db.execute("UPDATE projection SET body=?", (b"stale",))
                else:
                    db.execute("UPDATE projection SET body=(SELECT body FROM effects)")
            db.close()
        packets.append(observe(root, ref)["packet"])
    return dict(scenario=name, pending=extra, exit=first["exit"], decisions=results, tools=used,
                counts=[p and p["count"] for p in packets],
                projection=[p and p["projection"] for p in packets],
                verdict=score(ref, True, packets))


def run(output):
    identity = pins()
    with output.open("x") as log, tempfile.TemporaryDirectory(prefix="m5-challenge-") as folder:
        def emit(row):
            print(json.dumps(row, sort_keys=True), file=log, flush=True)
        emit(dict(start=time.time_ns(), identity=identity))
        scratch = Path(folder).resolve()
        for i, name in enumerate(SCENARIOS):
            template = scratch / str(i)
            ref = setup(template, 400 + i, name)
            for extra in (False, True):
                root = scratch / "copy"
                shutil.copytree(template, root)
                row = trial(root, ref, name, extra)
                emit(row)
                check(row, name, extra)
                shutil.rmtree(root)
        need(pins() == identity, "changed implementation")
        emit(dict(end=time.time_ns(), passed=True))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
