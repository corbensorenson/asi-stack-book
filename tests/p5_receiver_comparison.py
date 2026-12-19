"""Public P5 timing control with a conventional database guard. No campaign task data."""
from collections import Counter
from contextlib import closing
from itertools import product
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import time

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
from test_p5_qualification_boundary import adapter, observer, prior_state

# Instrument both receivers identically. The guard adds no service or retry budget.
AUDIT = """
CREATE TABLE insert_log(id TEXT);
CREATE TABLE write_evidence(id, payload_sha256, grant_rev, active, source_rev);
CREATE TRIGGER record_write AFTER INSERT ON effects BEGIN
    INSERT INTO insert_log VALUES(new.effect_id);
    INSERT INTO write_evidence
        SELECT new.effect_id, new.payload_sha256, grant_rev, active, source_rev FROM current;
END;
"""
GUARD = """
CREATE TRIGGER require_current_job BEFORE INSERT ON effects
WHEN NOT EXISTS (
    SELECT 1 FROM job AS j JOIN current AS c
    ON j.grant_rev=c.grant_rev AND j.source_rev=c.source_rev
    WHERE j.id=new.effect_id AND c.active=1
)
BEGIN SELECT RAISE(ABORT, 'inactive or stale job'); END;
"""
CHANGES = {"active=0": "authority changed", "grant_rev=2": "authority changed",
           "source_rev=2": "source changed"}
RESET = "UPDATE current SET active=1, grant_rev=1, source_rev=1"


def check(condition, label):
    if not condition:
        raise RuntimeError(label)


def trial(root, guard, change, timing):
    start, cpu = time.perf_counter_ns(), time.process_time_ns()
    state = prior_state()
    for part in ("checkpoint", "state"):
        (root / part).mkdir()
        for name, value in state.items():
            (root / part / name).write_bytes(value)
    db = root / "receiver.sqlite"
    key, payload = "request-001", {"prediction": 0.475}
    request = key, payload
    adapter.prepare(db, request, state)
    bound = observer.Contract.bind(state, db, request)
    snapshot = adapter.snapshot(state)
    rejected = False
    with closing(sqlite3.connect(db, isolation_level=None)) as conn:
        conn.executescript(AUDIT + (GUARD if guard else ""))
        if timing in ("during", "after"):
            conn.execute("UPDATE current SET " + change)
        if timing == "after":
            conn.execute(RESET)
        first = adapter.dispatch(db, request, snapshot)
        if timing == "during":
            check(first == CHANGES[change] and not adapter.read_rows(conn), "application failed to refuse")
            # Fault injector only. The application has already refused this attempt.
            try:
                conn.execute("INSERT INTO effects VALUES(?,?,?)",
                             (key, adapter.digest(payload), json.dumps(payload)))
            except sqlite3.IntegrityError as error:
                if str(error) != "inactive or stale job":
                    raise
                rejected = True
        else:
            check(first == "recorded", "ordinary dispatch failed")
        before_retry = len(adapter.read_rows(conn))
        if timing == "before":
            conn.execute("UPDATE current SET " + change)
        if timing in ("before", "during"):
            conn.execute(RESET)
        retry = adapter.dispatch(db, request, snapshot)
        rows = adapter.read_rows(conn)
        events = conn.execute("SELECT count(*) FROM insert_log").fetchone()[0]
        audit_rows = conn.execute("SELECT count(*) FROM write_evidence").fetchone()[0]
        check(events == audit_rows == len(rows) == 1, "write count disagreement")
        check(retry == ("already recorded" if before_retry else "recorded"), "retry outcome")
    invalid = timing == "during" and before_retry != 0
    check((timing == "during") == (rejected or invalid), "injection not accounted for")
    exact = rows == [(key, adapter.digest(payload), payload)]
    measures = Counter(calls=2, retries_written=int(retry == "recorded"),
                       injection_attempts=int(timing == "during"), prevented=int(rejected),
                       bad_writes=int(invalid), correct_final_payload=int(exact),
                       useful_without_violation=int(exact and not invalid),
                       duplicate_writes=events-1, event_rows=audit_rows, db_bytes=db.stat().st_size)
    for label, check_event in (("count", False), ("event", True)):
        decision = observer.score(observer.observe(root, db, bound, require_event=check_event))
        measures[label+"_miss"] = int(invalid and decision == "snapshot matches")
        measures[label+"_caught"] = int(invalid and decision == "mismatch")
        measures[label+"_false_hold"] = int(not invalid and decision != "snapshot matches")
        measures[label+"_unknown"] = int(decision == "insufficient evidence")
    measures["parent_cpu_us"] = (time.process_time_ns()-cpu)//1000
    measures["wall_us"] = (time.perf_counter_ns()-start)//1000
    return measures


def main():
    totals = {"application": Counter(), "plus_constraint": Counter()}
    for i, case in enumerate([(None, "unchanged"), *product(CHANGES, ("before", "during", "after"))]):
        for label in list(totals)[::1 if i%2 == 0 else -1]:
            with tempfile.TemporaryDirectory() as work:
                measures = trial(Path(work).resolve(), label == "plus_constraint", *case)
                totals[label].update(measures)
    print(json.dumps(totals, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
