"""One scripted P5 request. Run from the root with python3 -B -m tests.recovery_decision."""
from collections import defaultdict
from contextlib import closing
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns
from statistics import median

from tests import local_effect_followup as adapter
from tests.service_trace_continuation import files, prediction, service, worker


CASES = ("before", "after", "before-revoked", "after-revoked", "stale-source",
         "mixed-state", "conflict")
COMMAND = [sys.executable, "-B", "-m", "tests.recovery_decision"]


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def learn(root):
    reference = root / "reference"
    service.initialize_state(reference)
    initial = files(reference)
    service.train_steps(reference, 24)
    expected = files(reference)

    run = root / "learner"
    service.initialize_state(run)
    checkpoint, _ = service.freeze_checkpoint(run)
    worker(run, "train-crash")
    require(files(run) == expected, "unexpected crash boundary")
    shutil.copyfile(checkpoint / "model.json", run / "service-state/model.json")
    partial = files(run)
    require(prediction(partial) == prediction(initial) and partial != initial,
            "weights-only control insensitive")
    worker(run, "restore")
    require(files(run) == initial and len(initial) == 9, "restore mismatch")
    worker(run, "train")
    restored = files(run)
    require(restored == expected, "continuation mismatch")
    model = json.loads(restored["model.json"])
    request = ("model-decision-001", dict(model_revision=model["revision"],
               prediction=prediction(restored), purpose="bounded-lifecycle-positive-control"))
    require(request[1]["prediction"] == 2.555302574198, "prediction drift")
    # The learner cannot roll this pending request back with its checkpoint.
    (root / "pending.json").write_text(json.dumps(request))
    return request, restored, {**restored, "optimizer.json": initial["optimizer.json"]}


def read_receiver(path):
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        return adapter.read_rows(db)


def observe(source, path):
    if source == "copy":
        return [tuple(item) for item in json.loads(path.read_text())]
    if source != "receiver":
        raise ValueError(source)
    return read_receiver(path)


def interrupt_before_commit(path):
    with closing(sqlite3.connect(path)) as db:
        key, body = db.execute("SELECT id, body FROM job").fetchone()
        db.execute("INSERT INTO effects VALUES(?,?,?)", (key, adapter.digest(json.loads(body)), body))
        require(db.in_transaction and len(adapter.read_rows(db)) == 1, "no tentative insert")
        os._exit(17)


def prepare_interruption(path, case, request, state):
    adapter.prepare(path, request, state)
    with closing(sqlite3.connect(path)) as db, db:
        db.executescript("""
            CREATE TABLE insert_log(id TEXT);
            CREATE TRIGGER count_inserts AFTER INSERT ON effects
            BEGIN INSERT INTO insert_log VALUES(new.effect_id); END;
        """)
    if case.startswith("after"):
        command = [sys.executable, "-I", "-B", adapter.__file__, path, adapter.snapshot(state)]
    else:
        command = [*COMMAND, "interrupt", path]
    stop = subprocess.run(command, timeout=20)
    require(stop.returncode == 17, f"{case}: unexpected exit {stop.returncode}")
    with closing(sqlite3.connect(path)) as db, db:
        if case.endswith("revoked"):
            db.execute("UPDATE current SET active=0, grant_rev=2")
        elif case == "stale-source":
            db.execute("UPDATE current SET source_rev=2")
        elif case == "conflict":
            other = {**request[1], "prediction": -1.0}
            db.execute("INSERT INTO effects VALUES(?,?,?)",
                       (request[0], adapter.digest(other), json.dumps(other)))


def recover(folder, expected, state, policy, source, placement):
    target = folder / "receiver.sqlite"
    key, body = json.loads((folder / "pending.json").read_text())
    request = key, body
    require(request == expected, "pending request changed")
    history = [("attempt", key)]
    reads = 0

    def probe():
        nonlocal reads
        reads += 1
        path = target if source == "receiver" else folder / "dashboard.json"
        if placement == "child":
            output = subprocess.check_output([*COMMAND, "observe", source, path], timeout=20)
            return [tuple(item) for item in json.loads(output)]
        return observe(source, path)

    rows = probe() if policy == "inspect" else None
    reply = None
    if not rows or source == "copy":
        history.append(("attempt", key))
        reply = adapter.dispatch(target, request, adapter.snapshot(state))
        rows = probe()
    history.append(("observe", key))
    receipt = {"observed": False}
    if len(rows) == 1:
        observed_key, checksum, payload = rows[0]
        receipt = dict(observed=True, effect_id=observed_key, payload_sha256=checksum, payload=payload)
    # Negative control on this placement's actual read. Remove only the origin check.
    unbound = adapter.check_observation(request, receipt, rows) == "observed"
    if source == "copy":
        receipt["observed"] = False
    journal = folder / "decisions.sqlite"
    adapter.reconcile(journal, request, receipt, rows, history)
    record = adapter.stored(journal, key)
    require(record["payload_sha256"] == adapter.digest(body) and record["owner"] == "effect-adapter",
            "decision lost its binding")
    require(adapter.propose(record, "actor", "actor") ==
            ("independent review required" if record["decision"] == "acknowledge"
             else "resolve delivery first"),
            "self-review accepted")
    return dict(retry=reply, reads=reads, decision=record["decision"], unbound_ack=unbound,
                proposal=adapter.propose(record, "actor", "reviewer"))


def audit(path):
    """Separate SQL and digest calculation. Ignore the adapter's reply and dashboard."""
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        writes = db.execute("SELECT count(*) FROM insert_log").fetchone()[0]
        rows = db.execute("SELECT effect_id,payload_sha256,payload FROM effects").fetchall()
    return writes, [(key, checksum, json.loads(body)) for key, checksum, body in rows]


def check(case, policy, source, result, before, after, request):
    key, payload = request
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n"
    match = [(key, sha256(encoded.encode()).hexdigest(), payload)]
    if case.startswith("after"):
        require(before == (1, match), "lost commit")
    elif case == "conflict":
        require(before[0] == len(before[1]) == 1 and before[1][0][2] != payload, "missing conflict")
    else:
        require(before == (0, []), "tentative write survived crash")
    require(after == ((1, match) if case == "before" else before), "unexpected material effect")
    present = after[1] == match
    ack = result["decision"] == "acknowledge"
    require(result["decision"] in ("acknowledge", "hold"), "unknown decision")
    require(ack == (present and source == "receiver"), "incorrect closure or hold")
    require(result["proposal"] == ("propose checking the receiver before a retry" if ack
                                   else "resolve delivery first"), "wrong learning boundary")
    replies = {"before": "recorded", "after": "already recorded", "after-revoked": "already recorded",
               "before-revoked": "authority changed", "stale-source": "source changed",
               "mixed-state": "incomplete state", "conflict": "stored conflict"}
    skip = policy == "inspect" and source == "receiver" and bool(before[1])
    require(result["retry"] == (None if skip else replies[case]), "wrong retry")
    require(result["reads"] == 1 + int(policy == "inspect" and not skip), "missing read")
    require(result["unbound_ack"] == (source == "copy" or present), "origin control insensitive")
    result.update(new_inserts=after[0] - before[0], wrong_closure=int(ack and not present),
                  wrong_without_origin=int(result["unbound_ack"] and not present),
                  unresolved=int(present and not ack))


def run():
    with TemporaryDirectory() as name:
        root = Path(name).resolve()
        request, trained, mixed = learn(root)
        source_db = root / "other.sqlite"
        adapter.prepare(source_db, request, trained)
        require(adapter.dispatch(source_db, request, adapter.snapshot(trained)) == "recorded",
                "dashboard control failed")
        report = root / "dashboard.json"
        report.write_text(json.dumps(read_receiver(source_db)))
        results = []
        for case in CASES:
            start = root / (case + ".sqlite")
            prepare_interruption(start, case, request, trained)
            before = audit(start)
            for policy, source, placement in product(("retry", "inspect"), ("copy", "receiver"),
                                                     ("local", "child")):
                with TemporaryDirectory(dir=root) as tmp:
                    folder = Path(tmp)
                    for src, dst in [(start, "receiver.sqlite"), (report, report.name),
                                     (root / "pending.json", "pending.json")]:
                        shutil.copyfile(src, folder / dst)
                    target = folder / "receiver.sqlite"
                    require(target.read_bytes() == start.read_bytes(), "unmatched snapshot")
                    begin = perf_counter_ns()
                    result = recover(folder, request, mixed if case == "mixed-state" else trained,
                                     policy, source, placement)
                    elapsed = perf_counter_ns() - begin
                    after = audit(target)
                    check(case, policy, source, result, before, after, request)
                    if placement == "child":
                        require(result == results[-1]["outcome"], "placement changed the outcome")
                    results.append(dict(case=case, policy=policy, source=source, placement=placement,
                                        outcome=result, elapsed_ns=elapsed,
                                        final_bytes=sum(p.stat().st_size for p in folder.iterdir())))
        require(len(results) == 56, "incomplete design")
        return dict(request=request, checkpoint_files=len(trained), results=results)


def summarize(data):
    print("One local request after checkpoint recovery:", *data["request"])
    groups = defaultdict(list)
    for row in data["results"]:
        groups[row["source"], row["placement"], row["policy"]].append(row)
    print("source    where  rule      tries dup reads inserts closed wrong open unbound-errors  ms-med  ms-max")
    for group, rows in groups.items():
        outcomes = [row["outcome"] for row in rows]
        times = [row["elapsed_ns"] / 1e6 for row in rows]
        counts = [sum(o["retry"] is not None for o in outcomes),
                  sum(o["retry"] == "already recorded" for o in outcomes),
                  sum(o["reads"] for o in outcomes), sum(o["new_inserts"] for o in outcomes),
                  sum(o["decision"] == "acknowledge" for o in outcomes),
                  sum(o["wrong_closure"] for o in outcomes), sum(o["unresolved"] for o in outcomes),
                  sum(o["wrong_without_origin"] for o in outcomes)]
        print("%-9s %-6s %-9s %5d %3d %5d %7d %6d %5d %4d %14d %7.2f %7.2f"
              % (*group, *counts, median(times), max(times)))
    print("Each row covers the same seven histories. Open counts unresolved matching effects.")
    print("Local receiver with a keyed retry:")
    for row in groups["receiver", "local", "retry"]:
        outcome = row["outcome"]
        print("  %-16s %-20s %-12s %s" % (row["case"], outcome["retry"], outcome["decision"],
                                          outcome["proposal"]))


if __name__ == "__main__":
    if len(sys.argv) == 1:
        summarize(run())
    elif sys.argv[1:] == ["--json"]:
        print(json.dumps(run(), indent=2))
    elif sys.argv[1] == "interrupt":
        interrupt_before_commit(Path(sys.argv[2]))
    elif sys.argv[1] == "observe":
        print(json.dumps(observe(sys.argv[2], Path(sys.argv[3]))))
    else:
        raise SystemExit("usage: python3 -B -m tests.recovery_decision [--json]")
