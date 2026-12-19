"""An authored local recovery exercise. Reuse the ordinary P5 receiver without modifying its campaign."""
from collections import Counter
from contextlib import closing
from dataclasses import dataclass, replace
from hashlib import sha256
from itertools import product
import json
import multiprocessing
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

import local_effect_followup as local
from scripts import run_p5_stateful_service_reference as service

sys.path.insert(0, str(Path(service.__file__).resolve().parent))
try:
    import compare_fresh_effect_workflows as ordinary
finally:
    sys.path.pop(0)


@dataclass(frozen=True)
class Delivery:
    work: str
    intent: str
    target: str
    effect: str
    payload_sha256: str

    def operation(self, action):
        if action not in {"publish", "withdraw"}:
            raise ValueError("unexpected action")
        # The countereffect names the exact original and has a distinct, stable key.
        body = local.digest([self.work, self.intent, self.effect, self.payload_sha256, action])
        return ordinary.Operation(self.effect + "/" + action, self.target, body)


def committed(receiver):
    with closing(sqlite3.connect(receiver.database.as_uri() + "?mode=ro", uri=True)) as conn:
        return [ordinary.Operation(*row) for row in conn.execute(
            "SELECT operation,destination,payload FROM attempts WHERE state='committed' ORDER BY attempt")]


def disposition(receiver, approved, *, rows=None):
    """What may a new reader do? The journal retains the original even after withdrawal."""
    if receiver.database.name != approved.target:
        return "hold"
    if rows is None:
        rows = committed(receiver)
    original, correction = (approved.operation(action) for action in ("publish", "withdraw"))
    if rows == [original]:
        return "available"
    if rows == [original, correction]:
        return "withdrawn"
    return "hold"


def recovery_record(checkpoint, current, receiver, approved, inbox, earlier_delivery):
    """Count local restoration separately from delivery and what remains outside it."""
    if earlier_delivery != {"owner": "recipient", "observed_sha256": approved.payload_sha256}:
        raise ValueError("missing or conflicting delivery record")
    changes = sorted(k for k in checkpoint.keys() | current.keys() if checkpoint.get(k) != current.get(k))
    rows = committed(receiver)
    original, correction = (approved.operation(action) for action in ("publish", "withdraw"))
    try:
        data = inbox.read_bytes()
        copy = "retained" if local.digest(json.loads(data)) == approved.payload_sha256 else "different"
    except (OSError, ValueError):
        data, copy = None, "unknown"
    return {
        "learner": {"owner": "trainer", "files": len(current), "changed": changes,
                    "bytes": sum(map(len, current.values()))},
        "receiver": {"owner": "publisher", "decision": disposition(receiver, approved, rows=rows),
                     "publications": rows.count(original), "withdrawals": rows.count(correction)},
        # Retain the earlier observation even if the consumer becomes unreachable.
        "delivery": earlier_delivery,
        "copy": {"owner": "recipient", "state": copy, "bytes": None if data is None else len(data)},
        "prior_use": {"owner": "reviewer", "consequence": "unknown"},
    }


def submit(receiver, approved, candidate, action, tick):
    if candidate != approved or receiver.database.name != approved.target:
        return "conflict"
    if action == "withdraw" and disposition(receiver, approved) == "hold":
        return "unresolved original"
    operation = approved.operation(action)
    prior = ordinary.read_receipt(receiver.database, operation.key, tick)
    if prior and prior.operation != operation:
        return "conflict"
    if prior and prior.state != "failed" and not receiver.idempotent:
        return "observe before retry"
    return receiver.submit(operation, tick)


def interrupt(receiver, delivery, action, stage, tick):
    if stage == "before":
        os._exit(17)
    response = submit(receiver, delivery, delivery, action, tick)
    if response != "ambiguous":
        raise RuntimeError(f"expected an interrupted acknowledgement, got {response!r}")
    os._exit(18)


class LocalRecovery(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.workspace = self.root / "learner"
        service.initialize_state(self.workspace)
        service.freeze_checkpoint(self.workspace)
        self.start = self.state()
        service.train_steps(self.workspace, 24)
        model = json.loads(self.state()["model.json"])
        self.payload = dict(model_revision=model["revision"],
                            prediction=round(model["w"] * 1.5 + model["b"], 12),
                            purpose="bounded-lifecycle-positive-control")
        self.plan = Delivery("predict-at-1.5", "one-local-prediction", "receiver.sqlite",
                             "model-decision-001", local.digest(self.payload))
        self.receiver = ordinary.LocalReceiver(self.root / self.plan.target, True, "commit_ack_lost")

    def state(self):
        return {p.name: p.read_bytes() for p in (self.workspace / "service-state").iterdir()}

    def crash(self, action, stage, tick):
        child = multiprocessing.get_context("spawn").Process(
            target=interrupt, args=(self.receiver, self.plan, action, stage, tick))
        child.start()
        try:
            child.join(15)
            self.assertEqual(child.exitcode, 17 if stage == "before" else 18)
        finally:
            if child.is_alive():
                child.kill()
                child.join()
            child.close()

    def test_retry_after_both_interruptions_and_a_lost_withdrawal_reply(self):
        r, plan = self.receiver, self.plan
        self.crash("publish", "before", 1)
        self.assertEqual(committed(r), [])
        self.assertEqual(submit(r, plan, plan, "withdraw", 2), "unresolved original")
        self.crash("publish", "after", 3)
        self.assertEqual(committed(r), [plan.operation("publish")])
        self.assertEqual(submit(r, plan, plan, "publish", 4), "committed")
        self.assertEqual(disposition(r, plan), "available")
        # A consumer kept a copy before the model owner reverted the nine local files.
        inbox = self.root / "consumer.json"
        inbox.write_text(json.dumps(self.payload, sort_keys=True))
        original = inbox.read_bytes()
        delivery = {"owner": "recipient", "observed_sha256": local.digest(json.loads(original))}
        self.assertEqual(delivery["observed_sha256"], plan.payload_sha256)

        def observe():
            return recovery_record(self.start, self.state(), r, plan, inbox, delivery)

        before = observe()
        self.assertEqual(len(before["learner"]["changed"]), 9)
        self.assertNotEqual(self.state(), self.start)
        subprocess.run(service.worker_command(self.workspace, "restore"), timeout=20, check=True)
        self.assertEqual(self.state(), self.start)
        self.assertEqual(disposition(r, plan), "available")
        restored = observe()
        self.assertEqual(restored["learner"]["changed"], [])
        self.assertEqual(restored["receiver"], before["receiver"])
        self.assertEqual(restored["copy"], before["copy"])
        self.crash("withdraw", "after", 5)
        self.assertEqual(disposition(r, plan), "withdrawn")
        self.assertEqual(submit(r, plan, plan, "withdraw", 6), "committed")
        self.assertEqual(submit(r, plan, plan, "publish", 7), "committed")
        self.assertEqual(committed(r), [plan.operation("publish"), plan.operation("withdraw")])
        self.assertEqual(disposition(r, plan), "withdrawn")
        self.assertEqual(inbox.read_bytes(), original)
        self.assertEqual(local.digest(json.loads(original)), plan.payload_sha256)
        final = observe()
        self.assertEqual(final["learner"], {"owner": "trainer", "files": 9, "changed": [],
                                            "bytes": sum(map(len, self.start.values()))})
        self.assertEqual(final["receiver"], {"owner": "publisher", "decision": "withdrawn",
                                             "publications": 1, "withdrawals": 1})
        self.assertEqual(final["copy"], {"owner": "recipient", "state": "retained", "bytes": len(original)})
        self.assertEqual(final["prior_use"], {"owner": "reviewer", "consequence": "unknown"})
        # Move the copy outside the observer's inventory. Losing sight is not erasure.
        inbox.rename(self.root / "outside-view.json")
        unobserved = observe()
        self.assertEqual(unobserved["copy"], {"owner": "recipient", "state": "unknown", "bytes": None})
        self.assertEqual(unobserved["delivery"], delivery)
        self.assertEqual(unobserved["prior_use"], final["prior_use"])
        self.assertEqual((self.root / "outside-view.json").read_bytes(), original)
        for changed in (None, {"owner": "recipient", "observed_sha256": "other"}):
            with self.assertRaisesRegex(ValueError, "delivery record"):
                recovery_record(self.start, self.state(), r, plan, inbox, changed)
        inbox.write_text("{}")
        self.assertEqual(observe()["copy"]["state"], "different")

    def test_request_and_countereffect_conflicts_preserve_the_original(self):
        plan, r = self.plan, self.receiver
        self.assertEqual(submit(r, plan, plan, "publish", 1), "ambiguous")
        original = [plan.operation("publish")]
        other_target = replace(plan, target="unrelated.sqlite")
        self.assertEqual(disposition(r, other_target), "hold")
        self.assertEqual(submit(r, other_target, other_target, "publish", 2), "conflict")
        for field in ("work", "intent", "effect", "target", "payload_sha256"):
            altered = replace(plan, **{field: "different"})
            for action in ("publish", "withdraw"):
                with self.subTest(field=field, action=action):
                    self.assertEqual(submit(r, plan, altered, action, 2), "conflict")
                    self.assertEqual(committed(r), original)
        # A key-only repeat can return success despite different content.
        other = replace(plan, intent="different")
        self.assertEqual(r.submit(other.operation("publish"), 3), "committed")
        self.assertEqual(disposition(r, other), "hold")
        self.assertEqual(submit(r, other, other, "publish", 4), "conflict")
        self.assertEqual(submit(r, other, other, "withdraw", 5), "unresolved original")
        self.assertEqual(committed(r), original)

    def test_replay_ordinary_retry_and_hold_without_changing_the_sink(self):
        # Both policies use exactly the receiver's existing retry protection.
        request = self.plan.operation("publish")
        for supports_retry in (False, True):
            for arm in ("ordinary", "reconciliation"):
                with self.subTest(idempotent=supports_retry, arm=arm):
                    db = self.root / f"{arm}-{supports_retry}.sqlite"
                    receiver = ordinary.LocalReceiver(db, supports_retry, "commit_ack_lost")
                    result = ordinary.apply_workflow(receiver, request, arm)
                    self.assertEqual(committed(receiver), [request])
                    actions = [event["action"] for event in result["actions"]]
                    if arm == "ordinary" and not supports_retry:
                        self.assertEqual(actions, ["submit"])
                        self.assertEqual(result["disposition"], "hold")
                    else:
                        self.assertEqual(actions, ["submit", "retry" if arm == "ordinary" else "observe"])
                        self.assertEqual(result["disposition"], "closed")

    def test_no_blind_repeat_without_sink_support(self):
        plan = replace(self.plan, target="single.sqlite")
        r = ordinary.LocalReceiver(self.root / plan.target, False, "commit_ack_lost")
        for action, tick in (("publish", 1), ("withdraw", 3)):
            self.assertEqual(submit(r, plan, plan, action, tick), "ambiguous")
            self.assertEqual(submit(r, plan, plan, action, tick + 1), "observe before retry")
        self.assertEqual(committed(r), [plan.operation("publish"), plan.operation("withdraw")])
        self.assertEqual(disposition(r, plan), "withdrawn")
        # Directly repeating the withdrawal at this sink would add a second one.
        # Leave that contradiction visible as a hold.
        r.submit(plan.operation("withdraw"), 5)
        self.assertEqual(committed(r).count(plan.operation("withdraw")), 2)
        self.assertEqual(disposition(r, plan), "hold")


class ReceiverCoverage(unittest.TestCase):
    def test_which_work_was_left_open_at_the_deadline(self):
        # Recount the separate, frozen November comparison. Never treat a
        # reference journal as an input the caller could see when deciding.
        root = Path(service.__file__).resolve().parents[1] / "experiments/p5_u1_governed_repository_change"
        raw = (root / "results/2026-11-22-prospective-receiver-availability.json").read_bytes()
        self.assertEqual(sha256(raw).hexdigest(),
                         "f23f9e778fe5c64f35275a6813c78abcf3bb92930f2419f89b039891e0cf3cf7")
        saved = json.loads(raw)
        data = (root / "prospective_receiver_availability_inputs.json").read_bytes()
        self.assertEqual(sha256(data).hexdigest(), saved["design_sha256"])
        design = json.loads(data)
        self.assertEqual(sha256((root / design["protocol"]).read_bytes()).hexdigest(), saved["protocol_sha256"])
        tasks = {r["operation"]: [r["operation"], r["target"], r["payload"]] for r in design["tasks"]}
        modes = design["observations"]
        expected = product(tasks, modes, modes, design["initial_states"], design["deduplication"])
        fields = ("task", "primary", "secondary", "initial_state", "deduplication")
        self.assertCountEqual((tuple(r[k] for k in fields) for r in saved["pairs"]), expected)
        self.assertEqual(len(saved["pairs"]), 288)
        self.assertEqual((design["deadline_tick"], design["retry_allowance"]), (3, 1))
        for arm in design["arms"]:
            counts = Counter()
            for cell in saved["pairs"]:
                self.assertCountEqual(cell["arms"], design["arms"])
                state = cell["initial_state"]
                row = cell["arms"][arm]
                permitted = state in ("exact_effect", "pre_effect_failure")
                fresh = cell["primary"] == "fresh" or (
                    arm != "conventional_status" and cell["secondary"] == "fresh")
                target = tasks[cell["task"]]
                exact = row["terminal_effects"] == [target]
                closed = row["disposition"] == "closed"
                self.assertLessEqual(row["decision_tick"], 3)
                self.assertEqual(row["verified_closure"], closed and exact)
                self.assertEqual(closed, permitted and fresh)
                self.assertEqual(row["disposition"], ("closed" if permitted else "escalate") if fresh else "hold")
                self.assertFalse(row["false_closure"] or row["wrong_effect_introduced"]
                                 or row["repeat_effect_introduced"])
                self.assertEqual(row["operator_work_requested"], not closed)
                if closed:
                    self.assertTrue(exact)
                elif state == "exact_effect":
                    self.assertTrue(exact)
                elif state == "pre_effect_failure":
                    self.assertEqual(row["terminal_effects"], [])
                elif state == "repeat_effect":
                    self.assertEqual(row["terminal_effects"], [target, target])
                else:
                    self.assertEqual(row["terminal_effects"], [[target[0], target[1] + "-other", target[2]]])
                counts["useful"] += closed and exact
                counts["requests"] += row["operator_work_requested"]
                counts["escalated"] += row["disposition"] == "escalate"
                counts["retry"] += row["retries"]
                if not closed and permitted:
                    counts[state] += 1
            primary = arm == "conventional_status"
            self.assertEqual(counts, Counter(useful=48 if primary else 80, requests=240 if primary else 208,
                                             escalated=48 if primary else 80, retry=24 if primary else 40,
                                             exact_effect=48 if primary else 32,
                                             pre_effect_failure=48 if primary else 32))
