"""Local teaching extension to the P5 replay. One request per temporary database.

The original service and its outbox are read-only inputs. The interrupted
worker below is a separate SQLite example and never calls a remote service.
"""
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import sys


def digest(payload):
    data = json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n"
    return sha256(data.encode()).hexdigest()


def read_rows(connection):
    return [(key, checksum, json.loads(body)) for key, checksum, body in connection.execute(
        "SELECT effect_id,payload_sha256,payload FROM effects ORDER BY effect_id")]


def check_observation(expected, receipt, rows):
    key, payload = expected
    checksum = digest(payload)
    if receipt.get("observed") is not True or receipt.get("effect_id") != key:
        return "missing or unrelated observation"
    if receipt.get("payload") != payload or receipt.get("payload_sha256") != checksum:
        return "observation disagrees with request"
    if rows != [(key, checksum, payload)]:
        return "ledger disagrees with request"
    return "observed"


def reconcile(path, request, observation, rows, history):
    """Persist a local decision after the sink stops. No redelivery on a hold."""
    key, payload = request
    sequence = [kind for kind, item in history if item == key]
    reason = check_observation(request, observation, rows)
    if (not sequence or sequence[-1] != "observe" or "attempt" not in sequence
            or sequence.count("observe") != 1):
        reason = "missing attempt or final observation"
    record = dict(effect_id=key, payload_sha256=digest(payload), owner="effect-adapter",
                  observation_sha256=digest(observation), history_sha256=digest(sequence),
                  event_count=len(sequence),
                  reason=reason, decision="acknowledge" if reason == "observed" else "hold")
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS decisions(id TEXT PRIMARY KEY, body TEXT NOT NULL)")
        db.execute("BEGIN IMMEDIATE")
        prior = db.execute("SELECT body FROM decisions WHERE id=?", (key,)).fetchone()
        if prior:
            if json.loads(prior[0]) != record:
                raise ValueError("conflicting decision requires review")
        else:
            db.execute("INSERT INTO decisions VALUES(?,?)", (key, json.dumps(record, sort_keys=True)))


def stored(path, key):
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        row = db.execute("SELECT body FROM decisions WHERE id=?", (key,)).fetchone()
        return json.loads(row[0]) if row else None


def propose(record, author, reviewer):
    if record["decision"] != "acknowledge":
        return "resolve delivery first"
    if not author or not reviewer or author == reviewer:
        return "independent review required"
    return "propose checking the receiver before a retry"


def snapshot(state):
    return digest({name: sha256(data).hexdigest() for name, data in state.items()})


def prepare(path, request, state):
    """Freeze the intended prediction, nine file digests, grant and source revision."""
    key, payload = request
    with closing(sqlite3.connect(path)) as db, db:
        db.executescript("""
            CREATE TABLE job(id TEXT PRIMARY KEY, body TEXT, state_hash TEXT,
                             grant_rev INTEGER, source_rev INTEGER);
            CREATE TABLE current(grant_rev INTEGER, active INTEGER, source_rev INTEGER);
            CREATE TABLE effects(effect_id TEXT PRIMARY KEY, payload_sha256 TEXT, payload TEXT);
        """)
        db.execute("INSERT INTO current VALUES(1,1,1)")
        db.execute("INSERT INTO job VALUES(?,?,?,1,1)", (key, json.dumps(payload), snapshot(state)))


def dispatch(path, request, state_hash):
    key, payload = request
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        job = db.execute("SELECT * FROM job").fetchone()
        if key != job[0] or digest(payload) != digest(json.loads(job[1])):
            return "request conflict"
        rows = read_rows(db)
        if rows:
            if rows != [(key, digest(payload), payload)]:
                return "stored conflict"
            return "already recorded"
        revision, active, source = db.execute("SELECT * FROM current").fetchone()
        if not active or revision != job[3]:
            return "authority changed"
        if source != job[4]:
            return "source changed"
        if state_hash != job[2]:
            return "incomplete state"
        db.execute("INSERT INTO effects VALUES(?,?,?)", (key, digest(payload), json.dumps(payload)))
    return "recorded"


def retry_counts(request, history, attempts, outbox):
    """Count replies in the local outage example, or leave the count open.

    The caller has a separate delivery decision. Compare the event list with
    the samples taken after sends and outbox writes. These samples share a
    recorder, so agreement cannot detect a loss common to all three lists.
    """
    key, payload = request
    events = [kind for kind, item in history if item == key]
    sends = [(sent, reply, rows) for sent, reply, rows in attempts if sent[0] == key]
    writes = [item for item in outbox if item["effect_id"] == key]
    if not sends or sends[0] != (request, (False, "partition_or_unavailable"), []):
        return None
    expected = [dict(effect_id=key, payload=payload, state=state, owner="effect-adapter")
                for state in ("pending", "acknowledged")]
    if writes != expected:
        return None
    retries = len(sends) - 1
    timeline = ["attempt", "pending"] + ["attempt"] * retries + ["acknowledged", "observe"]
    if not retries or events != timeline:
        return None
    row = [(key, digest(payload), payload)]
    for index, (sent, reply, rows) in enumerate(sends[1:]):
        expected_reply = (True, "accepted" if index == 0 else "duplicate")
        if sent != request or reply != expected_reply or rows != row:
            return None
    return {"attempts": len(sends), "retries": retries, "duplicate_replies": retries - 1}


def compare_delivery(target, expected, receipt):
    """Read a fresh, single-request target chosen by the caller before dispatch.

    This records one observation. It does not change the outbox, send a retry,
    certify a whole deployment or resolve an earlier disputed report.
    """
    try:
        with closing(sqlite3.connect(target.as_uri() + "?mode=ro", uri=True, timeout=1)) as db:
            rows = read_rows(db)
    except (sqlite3.Error, ValueError, TypeError):
        rows = None
    reason = "target unavailable" if rows is None else check_observation(expected, receipt, rows)
    return {
        "target": target.name,
        "request_sha256": digest(expected),
        "report_sha256": digest(receipt),
        "observed_rows": None if rows is None else len(rows),
        "rows_sha256": None if rows is None else digest(rows),
        "reason": reason,
        "decision": "matched" if reason == "observed" else "hold",
    }


if __name__ == "__main__":
    # The test launches this worker on its private copy. Read the pending
    # intent from disk, commit, then terminate before sending any reply.
    path = Path(sys.argv[1])
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        key, body = db.execute("SELECT id, body FROM job").fetchone()
    if dispatch(path, (key, json.loads(body)), sys.argv[2]) != "recorded":
        raise RuntimeError("expected a fresh commit")
    os._exit(17)
