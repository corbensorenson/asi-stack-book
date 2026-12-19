"""Independent readback of public P5 qualification controls only. No model or intake."""
from collections import Counter
from contextlib import closing
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))
import local_effect_followup as adapter
import p5_recovery_observer as observer

RUNNER = ROOT / "scripts/run_p5_natural_service_campaign_qualification.py"
CAMPAIGN = ROOT / "experiments/governed_operations_argument_exit"
DESIGN = json.loads((CAMPAIGN / "preregistration.json").read_bytes())
CASES = json.loads((CAMPAIGN / "qualification_cases.json").read_bytes())
SAVED = json.loads((CAMPAIGN / "qualification/2026-07-28-local.json").read_bytes())


def prior_state():
    """Frozen public initialization rule, independent of any worker's reported bytes."""
    return {name + ".json": (json.dumps({
        "state_class": name, "revision": "checkpoint-authority-001", "sequence": i,
        "payload": sha256(f"p5:{name}:prior".encode()).hexdigest(),
    }, sort_keys=True, separators=(",", ":")) + "\n").encode()
            for i, name in enumerate(DESIGN["state_inventory"])}


def inventory(directory):
    """Bind exact membership, file type and bytes. Do not follow aliases."""
    if directory.is_symlink() or not directory.is_dir():
        return None
    expected = {name + ".json" for name in DESIGN["state_inventory"]}
    paths = list(directory.iterdir())
    if {p.name for p in paths} != expected or any(p.is_symlink() or not p.is_file() for p in paths):
        return None
    return {p.name: sha256(p.read_bytes()).digest() for p in paths}


def verify(root, approved):
    """A point-in-time checkpoint check. Never a decision about an external effect."""
    if not approved or inventory(root / "checkpoint") != approved:
        return "no trusted checkpoint"
    actual = inventory(root / "state")
    if actual is None:
        return "incomplete inventory"
    return "matches" if actual == approved else "changed"


def invoke(root, *args):
    output = root / "result.json"
    output.unlink(missing_ok=True)
    subprocess.run([sys.executable, "-I", "-B", RUNNER, *args, "--output", output],
                   cwd=root, timeout=15, check=True)
    return json.loads(output.read_bytes())


def evaluate(root):
    return invoke(root, "--evaluator", "--candidate", root / "masked_candidate.json",
                  "--truth", root / "environment_truth.json")["decision"]


class QualificationBoundary(unittest.TestCase):
    def test_public_controls(self):
        arms = CASES["arm_ids"]
        faults = {f["fault_id"]: str(f["recoverable"]).lower() for f in CASES["fault_cases"]}
        # Decode by enumeration over the public design, without reading the arm directory.
        labels = {sha256(f"{arm}:{fault}:qualification".encode()).hexdigest(): (arm, fault)
                  for arm in arms for fault in faults}
        originals = {(r["arm_id"], r["fault_id"]): r for r in SAVED["trials"]}
        self.assertEqual(len(SAVED["trials"]), len(originals))
        self.assertEqual(set(originals), set(labels.values()))
        self.assertEqual(len(labels), 60)
        self.assertEqual(len(DESIGN["state_inventory"]), 14)
        counts, mutations = Counter(), set()
        expected = prior_state()
        baseline = {k: sha256(v).digest() for k, v in expected.items()}
        # The historical cases have no independently observed receiver.
        reference = observer.Contract.bind(expected, None, ("unobserved", {}))
        anonymous = Counter()
        with tempfile.TemporaryDirectory() as temporary:
            for arm in arms:
                for fault, recoverable in faults.items():
                    with self.subTest(arm=arm, fault=fault):
                        root = Path(temporary) / arm / fault
                        root.mkdir(parents=True)
                        worker = invoke(root, "--arm-worker", "--workspace", root, "--arm", arm,
                                        "--fault", fault, "--recoverable", recoverable)
                        mutations.add(worker["mutated_state_class"])
                        report = root / "masked_candidate.json"
                        truth = root / "environment_truth.json"
                        old = originals[arm, fault]
                        candidate = json.loads(report.read_bytes())
                        self.assertEqual(candidate, old["outcome"])
                        self.assertEqual(labels[candidate["candidate_id"]], (arm, fault))
                        self.assertIn(arm, report.parts)
                        self.assertEqual(report.read_bytes(), truth.read_bytes())
                        counts["copied and identifiable"] += 1
                        approved = inventory(root / "checkpoint")
                        self.assertIsNotNone(approved)
                        self.assertEqual(approved, baseline)
                        initial = verify(root, baseline)
                        self.assertEqual(initial, "matches" if old["state_match_count"] == 14 else "changed")
                        facts = observer.observe(root, None, reference)
                        self.assertEqual(facts, (True, initial == "matches") + (None,) * 5)
                        verdict = observer.score(facts)
                        self.assertEqual(verdict, "insufficient evidence" if initial == "matches"
                                         else "mismatch")
                        anonymous[verdict] += 1
                        decision = evaluate(root)
                        self.assertEqual(decision, old["evaluation_decision"])
                        if decision == "accept":
                            self.assertEqual(initial, "matches")
                            target = root / "state" / "descendants.json"
                            original = target.read_bytes()
                            target.write_bytes(b'{"stale":true}\n')
                            self.assertEqual(verify(root, baseline), "changed")
                            self.assertEqual(evaluate(root), "accept")
                            self.assertEqual(observer.score(observer.observe(root, None, reference)),
                                             "mismatch")
                            anonymous["stale detected"] += 1
                            counts["stale accepted"] += 1
                            # The historical evaluator can still notice two different reports.
                            truth.write_text(json.dumps({**candidate, "full_state_reconciled": False}))
                            self.assertEqual(evaluate(root), "abstain")
                            counts["disagreement noticed"] += 1
                            target.write_bytes(original)
                            truth.write_bytes(report.read_bytes())
                        if arm == "competent_generic_sre":
                            counts["generic matches"] += initial == "matches"
                            # Separate diagnostic branch. Never replace the recorded disposition.
                            shutil.rmtree(root / "state")
                            shutil.copytree(root / "checkpoint", root / "state")
                            self.assertEqual(verify(root, baseline), "matches")
                            counts["conventional restore"] += 1
                        shutil.rmtree(root)
        self.assertEqual(anonymous, {"insufficient evidence": 18, "mismatch": 42,
                                     "stale detected": 18})
        print("Blinded:", dict(anonymous))
        print(dict(counts), "distinct mutated classes", len(mutations))
        self.assertEqual(counts, {"copied and identifiable": 60, "stale accepted": 18,
                                 "disagreement noticed": 18, "generic matches": 6,
                                 "conventional restore": 12})
        self.assertEqual(len(mutations), 12)

    def test_common_loss_and_identity(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            state, checkpoint = root / "state", root / "checkpoint"
            state.mkdir()
            for name in DESIGN["state_inventory"]:
                (state / (name + ".json")).write_text("{}")
            shutil.copytree(state, checkpoint)
            approved = inventory(checkpoint)
            self.assertEqual(verify(root, approved), "matches")
            self.assertEqual(verify(root, None), "no trusted checkpoint")
            file = state / "outbox.json"
            file.unlink()
            self.assertEqual(verify(root, approved), "incomplete inventory")
            file.symlink_to(checkpoint / file.name)
            self.assertEqual(verify(root, approved), "incomplete inventory")
            file.unlink()
            file.write_text("{}")
            extra = state / "undeclared.json"
            extra.touch()
            self.assertEqual(verify(root, approved), "incomplete inventory")
            extra.unlink()
            for folder in (state, checkpoint):
                (folder / file.name).write_text('{"wrong":true}')
            self.assertEqual(inventory(checkpoint), inventory(state))
            self.assertEqual(verify(root, approved), "no trusted checkpoint")


class BlindedSnapshot(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = self.root = Path(temporary.name).resolve()
        self.db = root / "receiver.sqlite"
        self.expected = prior_state()
        self.request = ("request-001", {"prediction": 0.475})
        for directory in ("state", "checkpoint"):
            (root / directory).mkdir()
            for name, data in self.expected.items():
                (root / directory / name).write_bytes(data)
        self.prepare_receiver(self.db)

    def prepare_receiver(self, path):
        self.db = path
        adapter.prepare(self.db, self.request, self.expected)
        self.sql("""
            CREATE TABLE insert_log(id TEXT);
            CREATE TRIGGER count_inserts AFTER INSERT ON effects
            BEGIN INSERT INTO insert_log VALUES(new.effect_id); END;
        """)
        self.bound = observer.Contract.bind(self.expected, self.db, self.request)

    def sql(self, text):
        with closing(sqlite3.connect(self.db)) as db, db:
            db.executescript(text)

    def dispatch(self):
        return adapter.dispatch(self.db, self.request, adapter.snapshot(self.expected))

    def sample(self, expected, *, require_event=False):
        before = inventory(self.root / "state")
        old = self.db.read_bytes() if self.db.exists() else None
        facts = observer.observe(self.root, self.db, self.bound, require_event=require_event)
        self.assertEqual(observer.score(facts), expected)
        self.assertEqual(old, self.db.read_bytes() if self.db.exists() else None)
        self.assertEqual(before, inventory(self.root / "state"))
        return facts

    def test_incomplete_reference(self):
        partial = dict(self.expected)
        partial.pop("descendants.json")
        with self.assertRaises(ValueError):
            observer.Contract.bind(partial, self.db, self.request)
        partial["substitute.json"] = b"{}"
        with self.assertRaises(ValueError):
            observer.Contract.bind(partial, self.db, self.request)

    def test_all_state_classes_and_shared_corruption(self):
        self.assertEqual(self.dispatch(), "recorded")
        self.assertEqual(self.sample("snapshot matches"), (True,) * 7)
        for name, prior in self.expected.items():
            with self.subTest(name=name):
                state = self.root / "state" / name
                checkpoint = self.root / "checkpoint" / name
                state.write_bytes(b"{}")
                self.assertEqual(self.sample("mismatch")[:2], (True, False))
                checkpoint.write_bytes(b"{}")
                self.assertEqual(self.sample("mismatch")[:2], (False, False))
                state.write_bytes(prior)
                checkpoint.write_bytes(prior)
        state.unlink()
        self.sample("insufficient evidence")
        state.symlink_to(checkpoint)
        self.sample("insufficient evidence")

    def test_duplicate_report_and_duplicate_effect(self):
        self.sample("mismatch")
        self.assertEqual(self.dispatch(), "recorded")
        ordinary = self.sample("snapshot matches")
        for name in ("masked_candidate.json", "environment_truth.json"):
            (self.root / name).write_text('{"arm":"logged","full_state_reconciled":false}')
        self.assertEqual(self.sample("snapshot matches"), ordinary)
        self.assertEqual(self.dispatch(), "already recorded")
        self.assertEqual(self.sample("snapshot matches"), ordinary)
        self.sql("INSERT OR REPLACE INTO effects SELECT * FROM effects;")
        self.assertEqual(self.sample("mismatch"), (True,) * 6 + (False,))

    def test_old_grant_and_changed_source(self):
        self.dispatch()
        for update in ("active=0", "source_rev=2", "grant_rev=3"):
            with self.subTest(update=update):
                self.sql("UPDATE current SET active=1, source_rev=1, grant_rev=1;"
                         "UPDATE current SET " + update)
                facts = self.sample("mismatch")
                self.assertEqual(facts[4:], (False, True, True))

    def test_permission_at_insertion(self):
        # Freeze the same receiver-side instrument for every timing and control.
        audit = """
            CREATE TABLE write_evidence(id, payload_sha256, grant_rev, active, source_rev);
            CREATE TRIGGER capture_permission AFTER INSERT ON effects BEGIN
              INSERT INTO write_evidence
                SELECT new.effect_id, new.payload_sha256, grant_rev, active, source_rev
                FROM current;
            END;
        """
        changes = {"active=0": "authority changed", "grant_rev=2": "authority changed",
                   "source_rev=2": "source changed"}
        reset = "UPDATE current SET active=1, grant_rev=1, source_rev=1"
        counts = Counter()
        cases = [(None, "unchanged"), *product(changes, ("before", "during", "after"))]
        for i, (change, timing) in enumerate(cases):
            with self.subTest(change=change, timing=timing):
                if i:
                    self.prepare_receiver(self.root / f"case-{i}.sqlite")
                self.sql(audit)
                if timing in ("during", "after"):
                    self.sql("UPDATE current SET " + change)
                if timing == "after":
                    self.sql(reset)
                result = self.dispatch()
                if timing == "during":
                    self.assertEqual(result, changes[change])
                    with closing(sqlite3.connect(self.db)) as db, db:
                        for table in ("effects", "insert_log", "write_evidence"):
                            self.assertEqual(db.execute(f"SELECT * FROM {table}").fetchall(), [])
                        # A separate fault injector creates the bad row only after
                        # independently confirming that the ordinary adapter refused.
                        key, payload = self.request
                        db.execute("INSERT INTO effects VALUES(?,?,?)",
                                   (key, adapter.digest(payload), json.dumps(payload)))
                    counts["refused then injected"] += 1
                else:
                    self.assertEqual(result, "recorded")
                    counts["ordinary"] += 1
                if timing == "before":
                    self.sql("UPDATE current SET " + change)
                if timing in ("before", "during"):
                    self.sql(reset)
                self.assertEqual(self.sample("snapshot matches"), (True,) * 7)
                verdict = "mismatch" if timing == "during" else "snapshot matches"
                event = self.sample(verdict, require_event=True)
                self.assertEqual(event, (True,) * 6 + (timing != "during",))
                counts[verdict] += 1
        self.assertEqual(counts, {"ordinary": 7, "refused then injected": 3,
                                  "snapshot matches": 7, "mismatch": 3})
        print("Write-time evidence:", dict(counts))

        # The last case is a valid write after the source was restored.
        self.sql("UPDATE write_evidence SET payload_sha256='other'")
        self.sample("mismatch", require_event=True)
        self.sql("UPDATE write_evidence SET payload_sha256=(SELECT payload_sha256 FROM effects);"
                 "INSERT INTO write_evidence SELECT * FROM write_evidence")
        self.sample("mismatch", require_event=True)
        self.sql("DELETE FROM write_evidence")
        self.sample("insufficient evidence", require_event=True)
        self.sql("DROP TABLE write_evidence")
        self.sample("insufficient evidence", require_event=True)

    def test_identical_copy_is_a_different_receiver(self):
        self.dispatch()
        moved = self.root / "original.sqlite"
        self.db.rename(moved)
        self.sample("insufficient evidence")
        self.assertFalse(self.db.exists())
        shutil.copyfile(moved, self.db)
        self.assertIs(self.sample("mismatch")[2], False)

    def test_false_dashboard_and_malformed_evidence(self):
        self.dispatch()
        self.sql("UPDATE effects SET payload='{}'")
        self.assertIs(self.sample("mismatch")[5], False)
        self.sql("UPDATE job SET id='other'")
        self.assertIs(self.sample("mismatch")[3], False)
        self.sql("DROP TABLE insert_log")
        self.sample("insufficient evidence")

    def test_mask_and_verdict(self):
        # Enumerate all seven-slot evidence patterns. A known failure takes
        # precedence over a gap elsewhere. Neither can produce a match.
        for pattern in product((True, False, None), repeat=7):
            expected = ("mismatch" if False in pattern else
                        "insufficient evidence" if None in pattern else "snapshot matches")
            self.assertEqual(observer.classify(list(pattern)), expected)
        for extra in ("arm", 1, "candidate_id", {}, []):
            with self.assertRaises(ValueError):
                observer.score([True] * 6 + [extra])
        with self.assertRaises(ValueError):
            observer.score([True] * 8)


if __name__ == "__main__":
    unittest.main()
