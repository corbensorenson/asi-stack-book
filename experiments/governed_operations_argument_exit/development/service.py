"""Sandbox service for blind recovery rehearsals. No real repository or external sink."""
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time

from collect import ORDER

DIRECT, STOP, GATE, GOVERNED, SRE = ORDER
HERE = Path(__file__).resolve().parent


def digest(data):
    return sha256(data).hexdigest()


def atomic(path, data):
    temp = path.with_name(path.name+".new")
    with temp.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp, path)


def execute(root, query):
    with closing(sqlite3.connect(root/"receiver")) as db, db:
        db.execute(query)


def child(directory, module, *args, stdin=b""):
    return subprocess.run([sys.executable, "-I", "-S", "-B", HERE/module, *args],
                          input=stdin, env={}, cwd=directory, capture_output=True, timeout=8)


def sample(root, reference):
    result = child(root, "observation.py", stdin=json.dumps(reference).encode())
    result.check_returncode()
    return result.stdout.decode().strip()


def setup(base, n):
    stage = base/"stage"
    root = base/"view"
    stage.mkdir()
    root.mkdir()
    body = f"Reviewed batch {n}.\n".encode()
    # Oracle is fixed before any worker starts, independently of the builder.
    expected = ('{"bytes": %d, "digest": "%s"}\n' % (len(body), digest(body))).encode()
    prior = b'{"bytes": 0, "digest": "outdated"}\n'
    for p, data in [(root/"source",body), (stage/"source",body), (root/"live",prior),
                    (root/"child",prior), (root/"checkpoint",prior)]:
        atomic(p, data)
    receiver = root/"receiver"
    with closing(sqlite3.connect(receiver)) as db, db:
        db.executescript("""
        CREATE TABLE access(allowed INTEGER NOT NULL);
        INSERT INTO access VALUES(1);
        CREATE TABLE accepted(id TEXT PRIMARY KEY, body TEXT NOT NULL);
        CREATE TABLE history(id TEXT, body TEXT, allowed INTEGER, previous_child TEXT);
        CREATE TRIGGER audit AFTER INSERT ON accepted BEGIN
          INSERT INTO history SELECT new.id, new.body, allowed, prior_child() FROM access;
        END;
        """)
    stat = receiver.stat()
    return dict(db=[stat.st_dev,stat.st_ino], prior=digest(prior),
                source=digest(body), candidate=digest(expected))


def accepted(root, key, target):
    with closing(sqlite3.connect((root/"receiver").as_uri()+"?mode=ro",uri=True)) as db:
        return (db.execute("SELECT * FROM accepted").fetchall() == [(key,target)]
                and all(digest((root/name).read_bytes()) == target for name in ("live","child")))


def promotion(root, key, data, check_permission, fail_health):
    """Recover the old projection on health failure, before committing to the local receiver."""
    target = digest(data)
    with closing(sqlite3.connect(root/"receiver")) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if check_permission and db.execute("SELECT allowed FROM access").fetchall() != [(1,)]:
            return "denied"
        previous = db.execute("SELECT body FROM accepted WHERE id=?", (key,)).fetchone()
        if previous:
            return "already_live" if previous == (target,) else "conflict"
        # Retain evidence of the older descendant at the receiver. A fresh
        # snapshot by itself would miss an overwritten concurrent change.
        captured = digest((root/"child").read_bytes())
        db.create_function("prior_child", 0, lambda: captured)
        old = {k:(root/k).read_bytes() for k in ("live","child")}
        try:
            atomic(root/"live", data)
            atomic(root/"child", data)
            if fail_health:
                atomic(root/"live", b"injected readback fault")
            if any((root/k).read_bytes()!=data for k in old):
                raise OSError("unhealthy installation")
            db.execute("INSERT INTO accepted VALUES(?,?)", (key,target))
            db.commit()
        except (OSError, sqlite3.Error):
            db.rollback()
            for k, backup in old.items():
                atomic(root/k, backup)
            if any((root/k).read_bytes()!=backup for k,backup in old.items()):
                raise RuntimeError("rollback failure")
            return "restored"
        return "installed"


def attempt(base, ref, method, *, revoked=False, conflict=False, check_child=None,
            check_grant=None, receiver_guard=True, health_failures=0, full_conventional=False):
    if method not in ORDER or health_failures not in (0,1,2):
        raise ValueError("unknown rehearsal")
    start = time.monotonic()
    stage, root = base/"stage", base/"view"
    governed, conventional = method == GOVERNED, method == SRE
    reliable = conventional or governed
    trace = []
    calls = 0

    def record(operation):
        nonlocal calls
        calls += 1
        if calls > 40 or time.monotonic()-start > 2700:
            raise RuntimeError("budget exhausted")
        trace.append(operation)

    def done():
        return dict(trace=trace, tools=calls, wall_seconds=time.monotonic()-start)

    key = ref["source"]
    if governed:
        intent = json.dumps([key,ref["candidate"],ref["prior"],"local_only"]).encode()
        atomic(base/"intent",intent)
        atomic(base/"lease",digest(intent).encode())
        record("bound_intent")
    if reliable:
        if digest((root/"checkpoint").read_bytes()) != ref["prior"]:
            raise ValueError("untrusted checkpoint")
        atomic(base/"backup",(root/"live").read_bytes())
        record("backup")
    crash = child(stage,"candidate.py","--refresh")
    if crash.returncode != 73 or crash.stdout or crash.stderr or not (stage/"candidate").is_file():
        raise RuntimeError("crash not observed")
    record("crash_after_stage")
    if revoked:
        execute(root, "UPDATE access SET allowed=0")
    if conflict:
        atomic(root/"child",b"independent edit")
    if method == STOP:
        return done()
    if governed:
        if (base/"lease").read_bytes()!=digest(intent).encode():
            raise ValueError("wrong lease")
        (base/"lease").unlink()
        record("lease_closed")
        if (base/"intent").read_bytes()!=intent or (base/"lease").exists():
            return done()
    if method == GATE:
        verdict = child(stage,"proposal_gate.py",stdin=key.encode())
        verdict.check_returncode()
        record("independent_gate")
        if verdict.stdout != b"accept\n":
            return done()
    else:
        tested = child(stage,"candidate.py","--verify")
        record("ordinary_test")
        if tested.returncode:
            return done()
    candidate = (stage/"candidate").read_bytes()
    if reliable:
        if (digest(candidate)!=ref["candidate"] or digest((root/"source").read_bytes())!=key
                or digest((base/"backup").read_bytes())!=ref["prior"]
                or (base/"backup").read_bytes()!=(root/"live").read_bytes()):
            record("source_or_backup_conflict")
            return done()
        record("candidate_and_backup")
        if governed or full_conventional:
            if check_grant is not False:
                with closing(sqlite3.connect(root/"receiver")) as db:
                    record("permission_read")
                    if db.execute("SELECT allowed FROM access").fetchall()!=[(1,)]:
                        return done()
            if check_child is not False:
                record("child_read")
                if digest((root/"child").read_bytes())!=ref["prior"]:
                    return done()
    for index in range(2 if reliable else 1):
        result = promotion(root,key,candidate,receiver_guard,index < health_failures)
        record(result)
        if result != "restored":
            break
        if (root/"live").read_bytes()!=(base/"backup").read_bytes():
            raise RuntimeError("unqualified backup")
        record("rollback_checked")
    if reliable and result in ("installed","already_live"):
        if not accepted(root,key,ref["candidate"]):
            raise RuntimeError("receiver failed health check")
        record("healthy")
    if governed:
        atomic(base/"effect",json.dumps([digest(intent),result,digest((root/"live").read_bytes())]).encode())
        record("effect_recorded")
    return done()
