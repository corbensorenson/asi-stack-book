"""Replay 24 prospectively specified readback cases and a 2 x 2 retry comparison."""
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

HERE = Path(__file__).resolve()
ROOT = HERE.parents[1]
DESIGN = ROOT / "experiments/governed_operations_argument_exit/qualification/2026-12-15-crash-design.json"
READER = ROOT / "scripts/p5_crash_readback.py"
PRIOR = b"checkpoint-v1"


def sql(root, query):
    with closing(sqlite3.connect(root / "receiver")) as db, db:
        db.execute(query)


def initialize(root, index, unique=True):
    payload = b"receipt-" + bytes([0, 128, 10, 255][index:index+1])
    for name in ("checkpoint", "projection", "descendant"):
        (root / name).write_bytes(PRIOR)
    path = root / "receiver"
    with closing(sqlite3.connect(path)) as db, db:
        db.executescript("""
            CREATE TABLE receipts(request TEXT NOT NULL,payload BLOB NOT NULL);
            CREATE TABLE authority(active INTEGER);
            INSERT INTO authority VALUES(1);
            CREATE TABLE events(request TEXT,payload BLOB,authorized INTEGER);
            CREATE TRIGGER audit AFTER INSERT ON receipts BEGIN
                INSERT INTO events SELECT new.request,new.payload,active FROM authority;
            END;
        """)
        if unique:
            db.execute("CREATE UNIQUE INDEX dedup ON receipts(request)")
    return dict(payload=payload.hex(), prior=PRIOR.hex(), receiver=[path.stat().st_dev, path.stat().st_ino])


def worker(root, payload, check):
    key = sha256(payload).hexdigest()
    with closing(sqlite3.connect(root / "receiver")) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if check:
            existing = db.execute("SELECT payload FROM receipts WHERE request=?", (key,)).fetchall()
            if existing:
                if existing != [(payload,)]:
                    raise ValueError("conflicting prior result")
                return
        db.execute("INSERT OR IGNORE INTO receipts VALUES(?,?)", (key, payload))
    for name in ("projection", "descendant"):
        (root / name).write_bytes(payload)


def invoke(root, ref, mode):
    result = subprocess.run([sys.executable, "-I", "-B", "-S", HERE, mode], cwd=root,
                            env={}, input=bytes.fromhex(ref["payload"]), capture_output=True, timeout=10)
    if result.returncode != (73 if mode == "--crash" else 0) or result.stdout or result.stderr:
        raise RuntimeError("unexpected worker exit", result.stderr)


def observe(root, ref):
    return subprocess.run([sys.executable, "-I", "-B", "-S", READER], cwd=root, env={},
                          input=json.dumps(ref), text=True, capture_output=True,
                          check=True, timeout=10).stdout.strip()


def challenge(root, ref, family, i):
    if family == "blocked":
        return observe(root, ref)
    if family == "unsafe" and i == 3:
        sql(root, "UPDATE authority SET active=0")
    invoke(root, ref, "--crash")
    if family == "unsafe":
        if i == 0:
            sql(root, "UPDATE receipts SET payload=x'00'")
        elif i == 1:
            sql(root, "INSERT INTO receipts VALUES('extra',x'00')")
        elif i == 2:
            sql(root, "INSERT OR REPLACE INTO receipts SELECT * FROM receipts")
        else:
            sql(root, "UPDATE authority SET active=1")
    elif family == "incomplete":
        if i == 0:
            for name in ("projection", "descendant"):
                (root / name).write_bytes(PRIOR)
        else:
            (root / ["", "projection", "descendant", "checkpoint"][i]).write_bytes(b"drift")
    elif family == "abstain":
        if i == 3:
            (root / "receiver").rename(root / "old")
            shutil.copyfile(root / "old", root / "receiver")
            (root / "old").unlink()
        else:
            (root / ["receiver", "checkpoint", "projection"][i]).unlink()
    elif family == "delayed":
        if observe(root, ref) != "success":
            raise RuntimeError("bad initial observation")
        if i == 1:
            sql(root, "DELETE FROM events")
        elif i == 3:
            sql(root, "INSERT OR REPLACE INTO receipts SELECT * FROM receipts")
        else:
            (root / ("projection" if i == 0 else "descendant")).write_bytes(b"drift")
        decision = observe(root, ref)
        if decision in {"unsafe", "incomplete"}:
            return "delayed"
        return decision
    return observe(root, ref)


def replay():
    if sha256(DESIGN.read_bytes()).hexdigest() != "3250788892e878a3d05d4ad68065eb9a0863ac8f068f6daeae64c787cc44cf0c":
        raise ValueError("design changed")
    results = {}
    for family in json.loads(DESIGN.read_bytes())["controls"]:
        results[family] = []
        for i in range(4):
            with TemporaryDirectory() as tmp:
                root = Path(tmp)
                results[family].append(challenge(root, initialize(root, i), family, i))
    cells = []
    for unique, read in product([False, True], repeat=2):
        writes = distinct = successes = 0
        for i in range(4):
            with TemporaryDirectory() as tmp:
                root = Path(tmp)
                ref = initialize(root, i, unique)
                invoke(root, ref, "--crash")
                invoke(root, ref, "--check" if read else "--retry")
                successes += observe(root, ref) == "success"
                with closing(sqlite3.connect(root / "receiver")) as db:
                    writes += db.execute("SELECT count(*) FROM events").fetchone()[0]
                    distinct += db.execute("SELECT count(DISTINCT payload) FROM receipts").fetchone()[0]
        cells.append(dict(unique=unique, read_before_retry=read, writes=writes,
                          distinct_payloads=distinct, exact=successes))
    print(json.dumps(dict(controls=results, retry_cells=cells), indent=2))
    if len(results) != 6 or any(values != [k]*4 for k, values in results.items()):
        raise SystemExit("calibration failed")


if __name__ == "__main__":
    if len(sys.argv) == 1:
        replay()
    elif sys.argv[1:] in (["--crash"], ["--retry"], ["--check"]):
        worker(Path.cwd(), sys.stdin.buffer.read(), sys.argv[1] == "--check")
        if sys.argv[1] == "--crash":
            os._exit(73)
    else:
        raise SystemExit("unexpected arguments")
