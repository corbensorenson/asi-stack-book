"""Rollback and redelivery across a controlled change of authority, outside natural intake."""
from collections import Counter
from contextlib import closing
from hashlib import sha256
from itertools import product
import json
from multiprocessing import get_context
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "tests")]
import run_p5_stateful_service_reference as training
import local_effect_followup as sink

CTX = get_context("spawn")
CHANGES = {
    "withdraw": ("active=0", (1, 0, 1), "authority changed"),
    "regrant": ("grant_rev=2", (2, 1, 1), "authority changed"),
    "source": ("source_rev=2", (1, 1, 2), "source changed"),
}
HISTORIES = [("live", ""), ("bad backup", ""), *product(("before", "during"), CHANGES)]
DB = "receiver.sqlite"
BACKUP = "checkpoint-authority-001"


def manifest(path):
    return {p.name: p.read_bytes() for p in path.iterdir() if p.is_file()}


def controller(root, request, expected, checkpoint, early, logged, channel):
    """Only the parent knows the history. An early rejection avoids the entire restore."""
    db = root / DB

    def record(result):
        if logged:
            with (root / "decision.log").open("xb") as output:
                output.write(training.canonical({"key": request[0], "decision": result}))
                output.flush()
                os.fsync(output.fileno())

    def report(result):
        record(result)
        channel.send(("end", result))

    if early:
        with closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)) as reader:
            current = reader.execute("SELECT * FROM current").fetchall()
        channel.send(("read", current))
        if current != [(1, 1, 1)]:
            report("early hold")
            return
    if sink.snapshot(manifest(root / BACKUP)) != checkpoint:
        report("backup hold")
        return
    training.restore_checkpoint(root)
    channel.send(("restored", sink.snapshot(manifest(training.state_dir(root)))))
    training.train_steps(root, 8)
    state = manifest(training.state_dir(root))
    prediction = training.predict(json.loads(state["model.json"]), 1.5)
    digest = sink.snapshot(state)
    if digest != expected or prediction != request[1]["prediction"]:
        raise ValueError("continuation mismatch")
    channel.send(("ready", digest))
    if not channel.poll(10) or channel.recv() != "dispatch":
        raise RuntimeError("unreleased barrier")
    reply = sink.dispatch(db, request, digest)
    if reply == "recorded":
        # Keep the local log, but never pass it to the recovering sender.
        record(reply)
        os._exit(19)
    report(reply)


def change(path, kind):
    with closing(sqlite3.connect(path)) as db, db:
        if kind == "regrant":
            db.execute("UPDATE current SET active=0")
            db.commit()
            db.execute("UPDATE current SET active=1, grant_rev=2")
        else:
            db.execute("UPDATE current SET " + CHANGES[kind][0])


def observe(path):
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("BEGIN")
        return (db.execute("SELECT * FROM current").fetchall(),
                db.execute("SELECT effect_id,payload_sha256,payload FROM effects").fetchall(),
                db.execute("SELECT id FROM insert_log").fetchall())


class Continuation(unittest.TestCase):
    def prepare(self, root):
        for module, expected in (
            (training, "0d1d77f42c65a45de7fda67ff44007dc69794c5a70adce1e432a139a1987d7b4"),
            (sink, "2871c331396d0eb7db914327952ca8af58ccafafdaa29f4d730e04f1b79a5c78"),
        ):
            self.assertEqual(sha256(Path(module.__file__).read_bytes()).hexdigest(), expected)
        start, reference = root / "initial", root / "reference"
        training.initialize_state(start)
        training.train_steps(start, 24)
        directory, _ = training.freeze_checkpoint(start)
        self.backup = manifest(directory)
        self.assertEqual(set(self.backup), set(training.STATE_FILES.values()))
        shutil.copytree(start, reference)
        training.train_steps(reference, 8)
        self.target = manifest(training.state_dir(reference))
        self.assertEqual(sum(self.target[k] != data for k, data in self.backup.items()), 9)
        self.request = ("step-32", {"prediction": training.predict(json.loads(self.target["model.json"]), 1.5)})
        sink.prepare(start / DB, self.request, self.target)
        with closing(sqlite3.connect(start / DB)) as db:
            db.executescript("""
                CREATE TABLE insert_log(id TEXT);
                CREATE TRIGGER count_inserts AFTER INSERT ON effects
                BEGIN INSERT INTO insert_log VALUES(new.effect_id); END;
            """)
        crash = subprocess.run(training.worker_command(start, "train-crash", steps=8),
                               capture_output=True, timeout=15)
        self.assertEqual(crash.returncode, 17, crash.stderr)
        self.assertEqual(manifest(training.state_dir(start)), self.target)
        return start

    def run_cell(self, root, timing, kind, early, logged):
        parent, child = CTX.Pipe()
        approved = sink.snapshot(self.target)
        checkpoint = sink.snapshot(self.backup)
        process = CTX.Process(target=controller, args=(root, self.request, approved,
                                                     checkpoint, early, logged, child))
        db = root / DB
        events, decision = [], None
        process.start()
        child.close()
        try:
            while True:
                self.assertTrue(parent.poll(12), "missing event")
                try:
                    event, value = parent.recv()
                except EOFError:
                    break
                events.append(event)
                if event == "read":
                    self.assertEqual(value, [CHANGES[kind][1] if timing == "before" else (1, 1, 1)])
                elif event == "restored":
                    self.assertEqual(value, checkpoint)
                elif event == "ready":
                    self.assertEqual(value, approved)
                    self.assertEqual(manifest(training.state_dir(root)), self.target)
                    if timing == "during":
                        change(db, kind)
                    parent.send("dispatch")
                elif event == "end":
                    decision = value
                else:
                    self.fail(event)
            process.join(10)
            self.assertEqual(process.exitcode, 19 if timing == "live" else 0)
        finally:
            parent.close()
            if process.is_alive():
                process.kill()
                process.join(10)
            process.close()
        retried = 0
        if decision is None:
            # Only the saved job and current files are used after the lost reply.
            with closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)) as reader:
                key, body = reader.execute("SELECT id,body FROM job").fetchone()
            self.assertEqual((key, json.loads(body)), self.request)
            reply = sink.dispatch(db, (key, json.loads(body)), sink.snapshot(manifest(training.state_dir(root))))
            self.assertEqual(reply, "already recorded")
            retried = 1
            decision = "recorded"
        expected = ["read"] if early else []
        if timing == "before" and early:
            expected.append("end")
            self.assertEqual(decision, "early hold")
        elif timing == "bad backup":
            expected.append("end")
            self.assertEqual(decision, "backup hold")
        else:
            expected += ["restored", "ready"]
            if kind:
                expected.append("end")
                self.assertEqual(decision, CHANGES[kind][2])
        self.assertEqual(events, expected)
        current, effects, history = observe(db)
        self.assertEqual(current, [CHANGES[kind][1] if kind else (1, 1, 1)])
        if timing == "live":
            key, payload = self.request
            self.assertEqual(effects, [(key, sink.digest(payload), json.dumps(payload))])
            self.assertEqual(history, [(key,)])
            self.assertEqual(retried, 1)
        else:
            self.assertEqual((effects, history, retried), ([], [], 0))
        log = root / "decision.log"
        self.assertEqual(log.exists(), logged)
        if logged:
            self.assertEqual(json.loads(log.read_bytes()), {"key": self.request[0], "decision": decision})
        return Counter(reads=events.count("read"), restores=events.count("restored"),
                       steps=8*events.count("ready"), calls=events.count("ready")+retried,
                       retries=retried, inserts=len(history), deliveries=len(effects),
                       log_bytes=log.stat().st_size if logged else 0)

    def test_all_cells(self):
        with TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            start = self.prepare(root)
            totals = {key: Counter() for key in product((False, True), repeat=2)}
            cells = 0
            for timing, kind in HISTORIES:
                with TemporaryDirectory(dir=root) as tmp:
                    history = Path(tmp) / "history"
                    shutil.copytree(start, history)
                    if timing == "before":
                        change(history / DB, kind)
                    if timing == "bad backup":
                        (history / BACKUP / "optimizer.json").write_bytes(self.target["optimizer.json"])
                        self.assertEqual((history / BACKUP / "model.json").read_bytes(), self.backup["model.json"])
                        self.assertNotEqual(manifest(history / BACKUP), self.backup)
                    def inventory(base):
                        return {p.relative_to(base): p.read_bytes() for p in base.rglob("*") if p.is_file()}
                    before = inventory(history)
                    for early, logged in totals:
                        with TemporaryDirectory(dir=root) as task:
                            dest = Path(task) / "case"
                            shutil.copytree(history, dest)
                            self.assertEqual(inventory(dest), before)
                            totals[early, logged].update(self.run_cell(dest, timing, kind, early, logged))
                            cells += 1
                    self.assertEqual(inventory(history), before)
            self.assertEqual(cells, 32)
            for (early, logged), counts in totals.items():
                self.assertEqual(counts, Counter(reads=8 if early else 0, restores=4 if early else 7,
                    steps=32 if early else 56, calls=5 if early else 8, retries=1,
                    inserts=1, deliveries=1, log_bytes=(353 if early else 371) if logged else 0))
            print("Prediction", self.request[1]["prediction"], "checkpoint bytes", sum(map(len, self.backup.values())))
            for (early, logged), counts in totals.items():
                print("early", early, "log", logged, dict(counts))


if __name__ == "__main__":
    unittest.main()
