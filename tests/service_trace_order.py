"""Read the schedules in docs/reader_manuscript_review.md before running."""
from contextlib import closing
import json
import os
from pathlib import Path
import select
import sqlite3
import subprocess
import sys
import tempfile
import unittest

import review_assignment as desk


def read(path):
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        return tuple(db.execute("SELECT * FROM " + table + " ORDER BY 1").fetchall()
                     for table in ("clock", "desk", "slips"))


def command(path, prepared, action, interruption):
    return [sys.executable, "-B", desk.__file__, str(path), json.dumps(prepared), action, interruption]


class ReviewOrder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.store = self.root / "review.sqlite"
        self.old = self.root / "old.sqlite"
        desk.initialize(self.store)
        with closing(sqlite3.connect(self.store)) as source, closing(sqlite3.connect(self.old)) as replica:
            source.backup(replica)
        self.prepared = json.loads(read(self.old)[1][0][1])
        self.other = json.loads(read(self.old)[1][1][1])
        self.env = dict(os.environ, PYTHONPATH=str(Path.cwd()))

    def worker(self, action="submit", stop="none", code=0, path=None, task=None):
        result = subprocess.run(command(path or self.store, task or self.prepared, action, stop),
                                capture_output=True, text=True, env=self.env, timeout=5)
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout.strip()

    def slip(self, task, tick=14):
        # Independent read. Ignore the writer's report and its encoding helper.
        _, desks, rows = read(self.store)
        self.assertEqual(len(rows), 1)
        number, body, printed = rows[0]
        self.assertEqual((number, json.loads(body), printed), (task["number"], task, tick))
        self.assertEqual(desks[number][3], 0)

    def change(self, query, args=()):
        with closing(sqlite3.connect(self.store)) as db, db:
            db.execute(query, args)

    def overlap(self, first, second):
        cmd = command(self.store, self.prepared, first, "pause")
        with subprocess.Popen(cmd, text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, env=self.env) as leader:
            try:
                self.assertTrue(select.select([leader.stdout], [], [], 5)[0])
                self.assertEqual(leader.stdout.readline(), "writing\n")
                self.assertEqual(self.worker(second), "unresolved")
                self.assertEqual(read(self.store), read(self.old))
                report, error = leader.communicate("finish\n", timeout=5)
                self.assertEqual(leader.returncode, 0, error)
                return report.strip()
            finally:
                if leader.poll() is None:
                    leader.kill()

    def test_withdrawal_serializes_first(self):
        self.assertEqual(self.overlap("withdraw", "submit"), "withdrawn")
        prior = read(self.store)
        self.assertFalse(json.loads(prior[1][0][1])["active"])
        self.assertEqual(self.worker(), "changed")
        self.assertEqual(desk.decide(self.store, self.prepared), "changed")
        self.assertEqual(prior, read(self.store))
        self.assertEqual(prior[2], [])
        self.assertEqual(prior[1][0][3], 1)

    def test_slip_serializes_first(self):
        self.assertEqual(self.overlap("submit", "withdraw"), "recorded")
        self.slip(self.prepared)
        self.assertEqual(self.worker("withdraw"), "withdrawn")
        before = read(self.store)
        self.assertFalse(json.loads(before[1][0][1])["active"])
        self.assertEqual(self.worker(), "already recorded")
        self.assertEqual(before, read(self.store))

    def test_disconnected_desk_cannot_use_its_old_copy(self):
        self.assertEqual(self.worker("withdraw"), "withdrawn")
        old_task = json.loads(read(self.old)[1][0][1])
        self.assertTrue(old_task["active"])
        before = read(self.store)
        missing = self.root / "disconnected.sqlite"
        self.assertEqual(self.worker(path=missing, task=old_task), "unresolved")
        self.assertFalse(missing.exists())
        self.assertEqual(self.worker(task=old_task), "changed")
        self.assertEqual(before, read(self.store))
        self.assertEqual(self.worker(task=self.other), "recorded")
        self.slip(self.other)

    def test_missing_review_leaves_the_second_route_open(self):
        self.change("UPDATE desk SET reviewed=NULL WHERE id=0")
        before = read(self.store)
        self.assertEqual(self.worker(), "review missing")
        self.assertEqual(read(self.store), before)
        self.assertEqual(self.worker(task=self.other), "recorded")
        self.slip(self.other)

    def test_evaluator_is_unavailable_then_returns(self):
        evaluator = self.root / "reviews.sqlite"
        body = desk.pack(self.prepared)
        with closing(sqlite3.connect(evaluator)) as db, db:
            db.execute("CREATE TABLE reviews (assignment TEXT PRIMARY KEY, approved INTEGER)")
            db.execute("INSERT INTO reviews VALUES (?, 1)", (body,))
        self.change("UPDATE desk SET reviewed=NULL WHERE id=0")
        before = read(self.store)
        # A pending reviewer owns a real writer lock. No decision can be read.
        with closing(sqlite3.connect(evaluator)) as reviewer:
            reviewer.execute("BEGIN EXCLUSIVE")
            self.assertIsNone(desk.request_review(evaluator, self.prepared))
            self.assertEqual(self.worker(), "review missing")
            self.assertEqual(before, read(self.store))
            self.assertEqual(self.worker(task=self.other), "recorded")
            self.slip(self.other)
        self.assertIsNone(desk.request_review(evaluator, self.other))
        result = desk.request_review(evaluator, self.prepared)
        self.assertEqual(result, body)
        self.change("UPDATE desk SET reviewed=? WHERE id=0", (result,))
        self.assertEqual(self.worker(), "recorded")
        self.assertEqual([json.loads(row[1]) for row in read(self.store)[2]], [self.prepared, self.other])

    def test_alias_changes_and_returns(self):
        for step, target in enumerate((21, 20), 2):
            rerouted = self.prepared | dict(target=target, alias_revision=step)
            body = desk.pack(rerouted)
            self.change("UPDATE desk SET current=?, reviewed=? WHERE id=0", (body, body))
            before = read(self.store)
            self.assertEqual(self.worker(), "changed")
            self.assertEqual(before, read(self.store))
        self.assertEqual(self.worker(task=rerouted), "recorded")
        self.slip(rerouted)

    def test_crash_and_reply_loss_have_different_recovery(self):
        prior = read(self.store)
        self.assertEqual(self.worker(stop="uncommitted", code=17), "")
        self.assertEqual(read(self.store), prior)
        self.assertEqual(self.worker(stop="lost_reply", code=18), "")
        self.slip(self.prepared)
        after = read(self.store)
        self.assertEqual(self.worker(), "already recorded")
        self.assertEqual(self.worker(task=self.prepared | {"text": "different work"}), "conflict")
        self.assertEqual(read(self.store), after)

    def test_deadline_is_inclusive(self):
        self.change("UPDATE clock SET tick=80")
        self.assertEqual(self.worker(), "recorded")
        self.slip(self.prepared, 80)
        self.change("UPDATE clock SET tick=81")
        before = read(self.store)
        self.assertEqual(self.worker(task=self.other), "ineligible")
        self.assertEqual(read(self.store), before)

    def test_each_changed_binding_requires_a_new_decision(self):
        for group, fields in (
            ("child", ["operation_id", "target_id", "acting_principal_id", "child_delegate_id",
                       "scope_id", "child_ceiling", "epoch", "parent_grant_id", "expires_at"]),
            ("parent", ["current_ceiling", "current_epoch", "current_grant_id"]),
            (None, ["approval", "target", "alias_revision"]),
        ):
            for field in fields:
                current = json.loads(read(self.old)[1][0][1])
                changed = current[group] if group else current
                changed[field] += 1
                with self.subTest(group=group, field=field):
                    body = desk.pack(current)
                    self.change("UPDATE desk SET current=?, reviewed=? WHERE id=0", (body, body))
                    prior = read(self.store)
                    self.assertEqual(desk.decide(self.store, self.prepared), "changed")
                    self.assertEqual(read(self.store), prior)

        self.assertEqual(self.worker(task=self.other), "recorded")
        self.slip(self.other)

    def test_invalid_delegation_is_insufficient_even_when_all_copies_agree(self):
        for group, field, value in (("parent", "revoked_grant_ids", [99, 100]),
                                     ("child", "child_ceiling", 5), ("child", "operation_id", 11),
                                     ("child", "scope_id", 31), ("child", "delegation_receipt", False),
                                     ("child", "epoch", 8)):
            current = json.loads(read(self.old)[1][0][1])
            current[group][field] = value
            body = desk.pack(current)
            self.change("UPDATE desk SET current=?, reviewed=? WHERE id=0", (body, body))
            prior = read(self.store)
            with self.subTest(field=field):
                self.assertEqual(desk.decide(self.store, current), "ineligible")
                self.assertEqual(read(self.store), prior)
        self.assertEqual(self.worker(task=self.other), "recorded")
        self.slip(self.other)
