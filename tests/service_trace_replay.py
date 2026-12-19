"""Read the seven existing P5 cases through the concurrent-effect consumer.

Run from a full checkout with loopback access and the source revision on main.
All calls go to the original runner. The probes only copy observations.
"""
from contextlib import ExitStack, closing
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts import run_p5_stateful_service_reference as service
from scripts import validate_concurrent_effect_ledger as ledger


def read(path):
    return json.loads(path.read_bytes())


def digest(payload):
    data = json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n"
    return sha256(data.encode()).hexdigest()


def sink_rows(root):
    db = root / "external-sink.sqlite"
    if not db.exists():
        return []
    with closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)) as conn:
        return [(key, checksum, json.loads(body)) for key, checksum, body in conn.execute(
            "SELECT effect_id,payload_sha256,payload FROM effects ORDER BY effect_id")]


def check_observation(expected, receipt, rows):
    key, payload = expected
    checksum = digest(payload)
    if not receipt.get("observed") or receipt.get("effect_id") != key:
        return "missing or unrelated observation"
    if receipt.get("payload") != payload or receipt.get("payload_sha256") != checksum:
        return "observation disagrees with request"
    if rows != [(key, checksum, payload)]:
        return "ledger disagrees with request"
    return "observed"


def capture(root, commit):
    """Sample disk after each operation, before the next step can replace it."""
    events, attempts, outbox, states = [], [], [], []
    send, write, load, hashes = service.send_effect, service.write_json, service.load, service.state_digests

    def send_and_read(port, key, payload, token):
        result = send(port, key, payload, token)
        events.append(("attempt", key))
        attempts.append(((key, deepcopy(payload)), result, sink_rows(root)))
        return result

    def copy_write(path, value):
        write(path, value)
        if path.name == "effect-outbox.json":
            item, = read(path)["items"]
            outbox.append(item)
            events.append((item["state"], item["effect_id"]))

    def copy_read(path):
        value = load(path)
        if path.name == "observer-receipt.json":
            events.append(("observe", value["effect_id"]))
        return value

    def copy_state(path):
        result = hashes(path)
        states.append({f.name: f.read_bytes() for f in path.glob("*.json")})
        return result

    # The frozen runner waits for the sink but leaves its two pipes open.
    # Keep their lifetime inside this replay without altering the runner.
    def sink_process(*args, **kwargs):
        return children.enter_context(subprocess.Popen(*args, **kwargs))

    processes = SimpleNamespace(Popen=sink_process, run=subprocess.run, PIPE=subprocess.PIPE,
                                TimeoutExpired=subprocess.TimeoutExpired)
    with (ExitStack() as children,
          patch.object(service, "subprocess", processes),
          patch.object(service, "send_effect", send_and_read),
          patch.object(service, "write_json", copy_write),
          patch.object(service, "load", copy_read),
          patch.object(service, "state_digests", copy_state)):
        result = service.build_result(root, commit)
    return result, events, attempts, outbox, states


class LocalServiceTrace(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = read(service.RESULT)
        cls.initial = read(ledger.CORPUS)["initial_state"]
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            commit = cls.record["custody"]["attested_source_commit"]
            cls.replay, cls.events, cls.attempts, cls.outbox, cls.states = capture(root, commit)
            cls.receipt = read(root / "observer-receipt.json")
            cls.rows = sink_rows(root)
            cls.restored = read(root / "restored-inference.json")
            model = read(root / "service-state/model.json")
            cls.request = ("model-decision-001", {
                "model_revision": model["revision"],
                "prediction": round(model["w"] * 1.5 + model["b"], 12),
                "purpose": "bounded-lifecycle-positive-control",
            })

    def test_original_result_and_continuation_bytes(self):
        self.assertEqual(self.replay, self.record)
        prior, crashed, weights, restored, trained = self.states
        self.assertEqual(set(prior), set(service.STATE_FILES.values()))
        self.assertEqual(len(prior), 9)
        self.assertTrue(all(crashed[k] != prior[k] for k in prior))
        self.assertEqual(weights, {**crashed, "model.json": prior["model.json"]})
        self.assertEqual(restored, prior)
        model = json.loads(prior["model.json"])
        self.assertEqual(self.restored["prediction"], model["w"] * 1.5 + model["b"])
        self.assertEqual(trained, crashed)

    def test_request_survives_retry_and_matches_stored_effect(self):
        first, retry, duplicate, refused = self.attempts
        key, payload = self.request
        row = [(key, digest(payload), payload)]
        self.assertEqual(first, (self.request, (False, "partition_or_unavailable"), []))
        self.assertEqual(retry, (self.request, (True, "accepted"), row))
        self.assertEqual(duplicate, (self.request, (True, "duplicate"), row))
        self.assertEqual(refused, (("revoked-effect-001", payload),
                                   (False, "revoked_or_invalid_credential"), row))
        self.assertEqual(self.outbox, [
            dict(effect_id=key, payload=payload, state=state, owner="effect-adapter")
            for state in ("pending", "acknowledged")])
        self.assertEqual(check_observation(self.request, self.receipt, self.rows), "observed")

    def test_agreement_on_an_old_view_cannot_close_a_new_request(self):
        # Counterexamples on copies. No additional requests or service changes.
        key, payload = self.request
        newer = (key, {**payload, "prediction": payload["prediction"] + 1})
        self.assertEqual(self.receipt["payload_sha256"], self.rows[0][1])
        self.assertEqual(check_observation(newer, self.receipt, self.rows),
                         "observation disagrees with request")
        for rows in ([], self.rows * 2, [("other", digest(payload), payload)]):
            self.assertEqual(check_observation(self.request, self.receipt, rows),
                             "ledger disagrees with request")
        for receipt in ({}, {**self.receipt, "effect_id": "other"}):
            self.assertEqual(check_observation(self.request, receipt, self.rows),
                             "missing or unrelated observation")
        for change in ({"payload": {}}, {"payload_sha256": "0" * 64}):
            self.assertEqual(check_observation(self.request, {**self.receipt, **change}, self.rows),
                             "observation disagrees with request")

    def test_transport_acknowledgement_cannot_close_effect(self):
        # Project only this key. Epoch and key number are abstract names.
        kinds = [kind for kind, key in self.events if key == self.request[0]]
        self.assertEqual(kinds, ["attempt", "pending", "attempt", "attempt", "acknowledged", "observe"])
        epoch = self.initial["authority_epoch"]
        mapped = {"attempt": "attempt", "acknowledged": "acknowledge", "observe": "observe"}
        events = [[mapped[k], 1, epoch, t, k == "acknowledged"]
                  for t, k in enumerate(kinds, 1) if k in mapped]
        # Even granting a receipt, the outbox write precedes observation.
        early = ledger.run(self.initial, events)
        self.assertFalse(early["accepted"])
        self.assertEqual(early["rejection_index"], 3)
        self.assertEqual(early["reasons"], ["terminal_without_observation"])
        # Treat the outbox write as transport only. No terminal event in P5.
        observed = [event for event in events if event[0] != "acknowledge"]
        self.assertEqual(ledger.run(self.initial, observed)["reasons"], ["observed_effect_left_open"])
        # Hypothetical checker input only. No such later receipt was emitted.
        later = ["acknowledge", 1, epoch, len(kinds) + 1, True]
        witness = ledger.run(self.initial, observed + [later])
        self.assertTrue(witness["accepted"])
        self.assertEqual(witness["final_state"]["attempted"], [1])
        self.assertEqual(witness["final_state"]["acknowledged"], [1])
        for field, value, reason in ((1, 2, "terminal_without_observation"),
                                     (3, 0, "logical_time_regression"),
                                     (4, False, "terminal_without_receipt")):
            changed = later.copy()
            changed[field] = value
            self.assertEqual(ledger.run(self.initial, observed + [changed])["reasons"], [reason])


class HistoricalReferenceInputs(unittest.TestCase):
    def test_recorded_artifact_bytes_at_recorded_edition(self):
        # The live validator separately compares all files against today's checkout.
        root = Path(__file__).resolve().parents[1]
        revision = "5ae6da1ef0b653d1248f83ca633e7658ac13dc4e"
        relative = "experiments/reference_trace/replay_results/2026-07-02-resource-flagship.json"

        def original(path):
            return subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=root)

        receipt = original(relative)
        self.assertEqual(receipt, (root / relative).read_bytes())
        items = json.loads(receipt)["tracked_artifacts"]
        self.assertEqual(len(items), 13)
        self.assertEqual(len({item["path"] for item in items}), 13)
        for item in items:
            with self.subTest(path=item["path"]):
                data = original(item["path"])
                self.assertEqual(sha256(data).hexdigest(), item["sha256"])
                self.assertEqual(len(data), item["bytes"])
                self.assertEqual(len(data.splitlines()), item["lines"])
