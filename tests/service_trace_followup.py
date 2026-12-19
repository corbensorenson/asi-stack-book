"""Run the current local follow-up, keeping the original P5 service replay intact.

From the repository root with the book environment and local loopback access,
run python3 -m unittest discover -s tests -p 'service_trace*.py' -v
"""
from contextlib import closing
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

import local_effect_followup as followup
from service_trace_replay import capture, digest, ledger, read, service, sink_rows


class LocalDeliveryFollowup(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.initial = read(ledger.CORPUS)["initial_state"]
        recorded = read(service.RESULT)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            result, cls.events, cls.attempts, cls.outbox, cls.states = capture(
                root, recorded["custody"]["attested_source_commit"])
            if result != recorded:
                raise ValueError("service result differs from the retained replay")
            model = read(root / "service-state/model.json")
            cls.request = ("model-decision-001", {
                "model_revision": model["revision"],
                "prediction": round(model["w"] * 1.5 + model["b"], 12),
                "purpose": "bounded-lifecycle-positive-control",
            })
            if cls.attempts[0][0] != cls.request or cls.outbox[-1]["payload"] != cls.request[1]:
                raise ValueError("unexpected request or outbox entry")
            cls.receipt = read(root / "observer-receipt.json")
            cls.rows = sink_rows(root)
            cls.checkpoint = read(root / "checkpoint-authority.json")
            cls.restored = read(root / "restored-inference.json")

    def project_decision(self, decision, history, observation, rows):
        """Check the committed decision against the request and separate readback."""
        key, payload = self.request
        kinds = [kind for kind, item in history if item == key]
        self.assertTrue(kinds and kinds[-1] == "observe")
        self.assertEqual(decision, {
            "effect_id": key, "owner": "effect-adapter", "decision": "acknowledge",
            "payload_sha256": digest(payload), "observation_sha256": digest(observation),
            "history_sha256": digest(kinds), "event_count": len(kinds), "reason": "observed",
        })
        self.assertEqual(observation, dict(observed=True, effect_id=key, payload=payload,
                                           payload_sha256=digest(payload)))
        self.assertEqual(rows, [(key, digest(payload), payload)])
        epoch = self.initial["authority_epoch"]
        events = [[kind, 1, epoch, t, False] for t, kind in enumerate(kinds, 1)
                  if kind in ("attempt", "observe")]
        events.append([decision["decision"], 1, epoch, decision["event_count"] + 1, True])
        result = ledger.run(self.initial, events)
        self.assertTrue(result["accepted"], result)
        self.assertEqual(result["final_state"]["acknowledged"], [1])
        return events

    def test_separate_decision_after_service_observation(self):
        # Close a separate decision only after the service has stopped.
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "followup.sqlite"
            args = (path, self.request, self.receipt, self.rows, self.events)
            followup.reconcile(*args)
            decision = followup.stored(path, self.request[0])
            self.assertEqual(self.project_decision(decision, self.events, self.receipt, self.rows),
                             [["attempt", 1, 7, tick, False] for tick in (1, 3, 4)] +
                             [["observe", 1, 7, 6, False], ["acknowledge", 1, 7, 7, True]])
            followup.reconcile(*args)
            self.assertEqual(followup.stored(path, self.request[0]), decision)
            with self.assertRaisesRegex(ValueError, "conflicting decision"):
                followup.reconcile(path, self.request, self.receipt, [], self.events)
            self.assertEqual(followup.stored(path, self.request[0]), decision)
            self.assertEqual(followup.propose(decision, "editor", "editor"), "independent review required")
            self.assertEqual(followup.propose(decision, "editor", "reviewer"),
                             "propose checking the receiver before a retry")
            reordered = self.events.copy()
            reordered[0], reordered[1] = reordered[1], reordered[0]
            with self.assertRaisesRegex(ValueError, "conflicting decision"):
                followup.reconcile(path, self.request, self.receipt, self.rows, reordered)
            for field, value in (("effect_id", "other"), ("payload_sha256", "0" * 64),
                                 ("observation_sha256", "0" * 64), ("event_count", 5),
                                 ("history_sha256", "0" * 64),
                                 ("decision", "hold"), ("owner", None)):
                with self.subTest(field=field), self.assertRaises(AssertionError):
                    self.project_decision({**decision, field: value}, self.events, self.receipt, self.rows)

    def test_shared_stale_views_need_an_independent_reference(self):
        # A known limit. Both observations and the desired request share an
        # outdated value. The local check cannot see a newer requirement.
        key, payload = self.request
        newer = (key, {**payload, "prediction": payload["prediction"] + 1})
        self.assertEqual(followup.check_observation(self.request, self.receipt, self.rows), "observed")
        self.assertEqual(followup.check_observation(newer, self.receipt, self.rows),
                         "observation disagrees with request")

    def test_hold_unresolved_observations(self):
        key, payload = self.request
        stale = {**payload, "prediction": payload["prediction"] + 1}
        old_view = {**self.receipt, "payload": stale, "payload_sha256": digest(stale)}
        old_rows = [(key, digest(stale), stale)]
        # Both views agree on the wrong value in the final case.
        cases = [
            (self.events[:-1], self.receipt, self.rows, "missing attempt or final observation"),
            (self.events + [("observe", key)], self.receipt, self.rows, "missing attempt or final observation"),
            (self.events, {}, self.rows, "missing or unrelated observation"),
            (self.events, self.receipt, [], "ledger disagrees with request"),
            (self.events, self.receipt, old_rows, "ledger disagrees with request"),
            (self.events, old_view, old_rows, "observation disagrees with request"),
        ]
        for events, observation, rows, reason in cases:
            with self.subTest(reason=reason), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "followup.sqlite"
                followup.reconcile(path, self.request, observation, rows, events)
                decision = followup.stored(path, key)
                self.assertEqual((decision["decision"], decision["owner"], decision["reason"]),
                                 ("hold", "effect-adapter", reason))
                self.assertEqual(followup.propose(decision, "editor", "reviewer"), "resolve delivery first")

    def test_interrupted_worker_reconciliation(self):
        # New local database, same trained request. No replay against the original service.
        key, payload = self.request
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            db = root / "external-sink.sqlite"
            trained = self.states[-1]
            followup.prepare(db, self.request, trained)
            worker = subprocess.run([sys.executable, "-B", followup.__file__, str(db),
                                     followup.snapshot(trained)], capture_output=True, timeout=20)
            self.assertEqual((worker.returncode, worker.stdout, worker.stderr), (17, b"", b""))
            before = sink_rows(root)
            self.assertEqual(before, self.rows)
            # Cancellation after commit blocks new work but leaves the first row intact.
            with closing(sqlite3.connect(db)) as conn, conn:
                conn.execute("UPDATE current SET active=0, grant_rev=2")
            self.assertEqual(followup.dispatch(db, self.request, followup.snapshot(trained)),
                             "already recorded")
            conflict = (key, {**payload, "prediction": 0.5 + payload["prediction"]})
            self.assertEqual(followup.dispatch(db, conflict, followup.snapshot(trained)), "request conflict")
            rows = sink_rows(root)
            self.assertEqual(rows, before)
            item, = rows
            observation = dict(observed=True, effect_id=item[0], payload_sha256=item[1], payload=item[2])
            events = [("attempt", key), ("observe", key)]
            path = root / "followup.sqlite"
            followup.reconcile(path, self.request, observation, sink_rows(root), events)
            self.project_decision(followup.stored(path, key), events, observation, rows)

    def test_decision_is_current_at_the_write(self):
        prior, _, weights_only, restored, trained = self.states
        # Recompute the same intended prediction for each recovery pair.
        # The weights-only copy and full restore agree on the model bytes.
        self.assertEqual(weights_only["model.json"], restored["model.json"])
        for expected, received, change, verdict in [
            (trained, trained, None, "recorded"),
            (trained, trained, "active=0", "authority changed"),
            (trained, trained, "grant_rev=3", "authority changed"),
            (trained, trained, "source_rev=2", "source changed"),
            (prior, restored, None, "recorded"),
            (prior, weights_only, None, "incomplete state"),
            (trained, {**trained, "model.json": prior["model.json"]}, None, "incomplete state"),
        ]:
            with self.subTest(change=change, verdict=verdict), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                db = root / "external-sink.sqlite"
                model = json.loads(expected["model.json"])
                payload = {**self.request[1], "model_revision": model["revision"],
                           "prediction": round(model["w"] * 1.5 + model["b"], 12)}
                request = self.request[0], payload
                followup.prepare(db, request, expected)
                if change:
                    with closing(sqlite3.connect(db)) as conn, conn:
                        conn.execute("UPDATE current SET " + change)
                result = followup.dispatch(db, request, followup.snapshot(received))
                self.assertEqual(result, verdict)
                row = (request[0], digest(payload), payload)
                self.assertEqual(sink_rows(root), [row] if verdict == "recorded" else [])

    def test_one_mismatch_at_a_time(self):
        key, payload = self.request
        for field, wrong, reason in (
            ("observed", False, "missing or unrelated observation"),
            ("effect_id", "other", "missing or unrelated observation"),
            ("payload", {}, "observation disagrees with request"),
            ("payload_sha256", "0" * 64, "observation disagrees with request"),
        ):
            with self.subTest(field=field):
                altered = {**self.receipt, field: wrong}
                self.assertEqual(followup.check_observation(self.request, altered, self.rows), reason)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            db = root / "external-sink.sqlite"
            trained = self.states[-1]
            current = followup.snapshot(trained)
            followup.prepare(db, self.request, trained)
            self.assertEqual(followup.dispatch(db, ("other", payload), current), "request conflict")
            self.assertEqual(sink_rows(root), [])
            with closing(sqlite3.connect(db)) as conn, conn:
                conn.execute("INSERT INTO effects VALUES(?,?,?)", (key, digest({}), "{}"))
            self.assertEqual(followup.dispatch(db, self.request, current), "stored conflict")
            self.assertEqual(sink_rows(root), [(key, digest({}), {})])
            for event in ([], [("observe", key)], [("observe", key), ("attempt", key)]):
                path = root / f"followup-{len(event)}.sqlite"
                followup.reconcile(path, self.request, self.receipt, self.rows, event)
                self.assertEqual(followup.stored(path, key)["decision"], "hold")

    def test_one_delivery_does_not_count_the_retries(self):
        key = self.request[0]
        full = [row for row in self.events if row[1] == key]
        histories = [full, [full[0], full[-1]], full[:3] + full[4:]]
        counts = []
        for history in histories:
            with self.subTest(history=history), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / "decision.sqlite"
                followup.reconcile(path, self.request, self.receipt, self.rows, history)
                decision = followup.stored(path, key)
                self.project_decision(decision, history, self.receipt, self.rows)
                counts.append(followup.retry_counts(self.request, history, self.attempts, self.outbox))
        self.assertEqual(counts, [
            {"attempts": 3, "retries": 2, "duplicate_replies": 1}, None, None])

    def test_retry_counts_require_matching_samples(self):
        key, payload = self.request
        first, accepted, duplicate = [row for row in self.attempts if row[0][0] == key]
        pending, acknowledged = self.outbox
        different = {**payload, "prediction": payload["prediction"] + 1}
        problem = (key, different)
        for changes in (
            dict(attempts=[]),
            dict(attempts=[accepted, duplicate]),
            dict(attempts=[first],
                 history=[(s, key) for s in ("attempt", "pending", "acknowledged", "observe")]),
            dict(attempts=[(self.request, (True, "accepted"), []), accepted, duplicate]),
            dict(attempts=[(self.request, first[1], self.rows), accepted, duplicate]),
            dict(attempts=[first, duplicate, accepted]),
            dict(attempts=[first, (problem, accepted[1], self.rows), duplicate]),
            dict(attempts=[first, accepted, (self.request, duplicate[1], [])]),
            dict(attempts=[first, accepted, (self.request, duplicate[1], self.rows * 2)]),
            dict(outbox=[pending]),
            dict(outbox=[acknowledged, pending]),
            dict(outbox=[pending, {**acknowledged, "payload": different}]),
            dict(history=[("attempt", key)] + self.events),
            dict(history=[self.events[1], self.events[0], *self.events[2:]]),
        ):
            inputs = dict(history=self.events, attempts=self.attempts, outbox=self.outbox)
            with self.subTest(change=list(changes)):
                self.assertIsNone(followup.retry_counts(self.request, **(inputs | changes)))

    def test_loss_in_all_samples_can_look_like_a_shorter_run(self):
        # Delete the duplicate from BOTH streams. The result is consistent
        # with one retry. The final row alone cannot expose the omission.
        key = self.request[0]
        full = [event for event in self.events if event[1] == key]
        sends = [row for row in self.attempts if row[0][0] == key]
        short = full[:3] + full[4:]
        self.assertIsNone(followup.retry_counts(self.request, full, sends[:2], self.outbox))
        self.assertEqual(followup.retry_counts(self.request, short, sends[:2], self.outbox),
                         {"attempts": 2, "retries": 1, "duplicate_replies": 0})
        # Adding another consistent duplicate changes only the attempt accounting.
        longer = full[:4] + [full[3]] + full[4:]
        self.assertEqual(followup.retry_counts(self.request, longer, sends + sends[-1:], self.outbox),
                         {"attempts": 4, "retries": 3, "duplicate_replies": 2})

    def test_reported_delivery_before_and_after_a_local_commit(self):
        # Compare a report of success with a different connection's view.
        # A prepared job is present throughout. Only commit makes the effect visible.
        key, payload = self.request
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "receiver.sqlite"
            check = followup.compare_delivery
            unknown = check(target, self.request, self.receipt)
            self.assertFalse(target.exists())
            self.assertIsNone(unknown["observed_rows"])
            self.assertEqual(unknown["decision"], "hold")
            followup.prepare(target, self.request, self.states[-1])
            # The earlier success report cannot establish a new local delivery.
            empty = check(target, self.request, self.receipt)
            with closing(sqlite3.connect(target)) as writer, writer:
                writer.execute("BEGIN IMMEDIATE")
                writer.execute("INSERT INTO effects VALUES (?,?,?)",
                               (key, digest(payload), json.dumps(payload)))
                early = check(target, self.request, self.receipt)
            late = check(target, self.request, self.receipt)
            self.assertEqual(early, empty)
            self.assertEqual((early["observed_rows"], early["decision"]), (0, "hold"))
            self.assertEqual(early["reason"], "ledger disagrees with request")
            self.assertEqual((late["observed_rows"], late["decision"]), (1, "matched"))
            self.assertEqual(late["rows_sha256"], digest(self.rows))
            self.assertEqual(early["report_sha256"], late["report_sha256"])
            self.assertNotEqual(early["rows_sha256"], late["rows_sha256"])
            self.assertEqual(check(target, self.request, {})["decision"], "hold")
            false_report = {**self.receipt, "effect_id": "different"}
            self.assertEqual(check(target, self.request, false_report)["decision"], "hold")

    def test_agreeing_on_the_wrong_receiver_does_not_move_the_row(self):
        with tempfile.TemporaryDirectory() as folder:
            intended = Path(folder) / "current.sqlite"
            obsolete = Path(folder) / "previous.sqlite"
            state = self.states[-1]
            for path in (intended, obsolete):
                followup.prepare(path, self.request, state)
            self.assertEqual(followup.dispatch(obsolete, self.request, followup.snapshot(state)),
                             "recorded")
            # Both the actor and its dashboard still point to the prior database.
            shared = followup.compare_delivery(obsolete, self.request, self.receipt)
            separate = followup.compare_delivery(intended, self.request, self.receipt)
            self.assertEqual((shared["decision"], shared["observed_rows"]), ("matched", 1))
            self.assertEqual((separate["decision"], separate["observed_rows"]), ("hold", 0))
            for field in ("request_sha256", "report_sha256"):
                self.assertEqual(shared[field], separate[field])
            self.assertNotEqual(shared["target"], separate["target"])
            # Disagreement authorizes neither a cleanup nor another delivery.
            self.assertEqual(followup.compare_delivery(obsolete, self.request, self.receipt), shared)
            self.assertEqual(followup.compare_delivery(intended, self.request, self.receipt), separate)

    @classmethod
    def check_replay(cls, samples):
        """Audit one complete scripted run. This verdict never dispatches or closes work."""
        expected = {"checkpoint", "states", "restored", "events", "outbox",
                    "attempts", "receipt", "rows", "decision"}
        if set(samples) != expected:
            return "incomplete record"
        if len(samples["states"]) != 5:
            return "inventory"
        prior, crashed, weights, restored, trained = samples["states"]
        files = "model optimizer scheduler rng cache backup derived_artifacts descendants credentials"
        names = {name + ".json" for name in files.split()}
        if any(set(snapshot) != names for snapshot in samples["states"]):
            return "inventory"
        manifest = {name[:-5]: sha256(data).hexdigest() for name, data in prior.items()}
        if samples["checkpoint"] != dict(checkpoint_id="checkpoint-authority-001",
                                         selected_before_mutation=True, state_digests=manifest):
            return "checkpoint"
        if (any(crashed[k] == prior[k] for k in names)
                or weights != {**crashed, "model.json": prior["model.json"]}
                or restored != prior or trained != crashed):
            return "restart"
        model = json.loads(prior["model.json"])
        if samples["restored"] != dict(model_revision=model["revision"],
                                       prediction=model["w"] * 1.5 + model["b"]):
            return "inference"
        key, payload = cls.request
        candidate = json.loads(trained["model.json"])
        if payload != dict(model_revision=candidate["revision"],
                           prediction=round(candidate["w"] * 1.5 + candidate["b"], 12),
                           purpose="bounded-lifecycle-positive-control"):
            return "request"
        other = "revoked-effect-001"
        expected_events = [("attempt", key), ("pending", key), ("attempt", key),
                           ("attempt", key), ("attempt", other), ("acknowledged", key),
                           ("observe", key)]
        if samples["events"] != expected_events:
            return "order"
        row = [(key, digest(payload), payload)]
        refused = ((other, payload), (False, "revoked_or_invalid_credential"), row)
        attempts = samples["attempts"]
        if len(attempts) != 4 or attempts[-1] != refused:
            return "refusal"
        counts = followup.retry_counts(cls.request, expected_events, attempts, samples["outbox"])
        if counts != dict(attempts=3, retries=2, duplicate_replies=1):
            return "delivery"
        observation = samples["receipt"]
        if observation.get("observed") is not True:
            return "observer"
        if followup.check_observation(cls.request, observation, samples["rows"]) != "observed":
            return "readback"
        kinds = [kind for kind, item in expected_events if item == key]
        record = dict(effect_id=key, owner="effect-adapter", decision="acknowledge",
                      payload_sha256=digest(payload), observation_sha256=digest(observation),
                      history_sha256=digest(kinds), event_count=6, reason="observed")
        return "matches local trace" if samples["decision"] == record else "journal"

    def replay_samples(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "followup.sqlite"
            followup.reconcile(path, self.request, self.receipt, self.rows, self.events)
            journal = followup.stored(path, self.request[0])
        self.project_decision(journal, self.events, self.receipt, self.rows)
        return dict(checkpoint=self.checkpoint, states=self.states, restored=self.restored,
                    events=self.events, attempts=self.attempts, outbox=self.outbox,
                    receipt=self.receipt, rows=self.rows, decision=journal)

    def test_missing_observations_cannot_confirm_the_whole_trace(self):
        baseline = self.replay_samples()
        self.assertEqual(self.check_replay(baseline), "matches local trace")
        for name in baseline:
            with self.subTest(missing=name):
                changed = baseline.copy()
                del changed[name]
                self.assertEqual(self.check_replay(changed), "incomplete record")
        for i, snapshot in enumerate(self.states):
            changed = deepcopy(baseline)
            del changed["states"][i]
            self.assertEqual(self.check_replay(changed), "inventory")
            for file in snapshot:
                with self.subTest(sample=i, file=file):
                    changed = deepcopy(baseline)
                    del changed["states"][i][file]
                    self.assertEqual(self.check_replay(changed), "inventory")
        for name in self.checkpoint["state_digests"]:
            with self.subTest(checkpoint=name):
                changed = deepcopy(baseline)
                changed["checkpoint"]["state_digests"][name] = "0" * 64
                self.assertEqual(self.check_replay(changed), "checkpoint")

    def test_consistent_delivery_alone_does_not_confirm_the_whole_trace(self):
        baseline = self.replay_samples()
        for key, prefix in (("events", "order"), ("attempts", "refusal"), ("rows", "readback"),
                            ("outbox", "delivery"), ("decision", "journal")):
            items = baseline[key] if key == "decision" else range(len(baseline[key]))
            for item in items:
                with self.subTest(sample=key, missing=item):
                    changed = deepcopy(baseline)
                    del changed[key][item]
                    self.assertEqual(self.check_replay(changed), prefix)
        for key, change, expected in (
            ("restored", dict(prediction=0.0), "inference"),
            ("receipt", dict(observed=1), "observer"),
            ("receipt", dict(effect_id="different"), "readback"),
            ("receipt", dict(payload_sha256="0" * 64), "readback"),
            ("decision", dict(owner="unassigned"), "journal"),
            ("decision", dict(history_sha256="0" * 64), "journal"),
        ):
            with self.subTest(sample=key, change=change):
                changed = deepcopy(baseline)
                changed[key].update(change)
                self.assertEqual(self.check_replay(changed), expected)
        changed = deepcopy(baseline)
        changed["outbox"][0]["owner"] = "unassigned"
        self.assertEqual(self.check_replay(changed), "delivery")
        changed = deepcopy(baseline)
        # Agreement across both training samples can still name the wrong revision.
        for i in (1, 4):
            model = json.loads(changed["states"][i]["model.json"])
            model["revision"] = "another-candidate"
            changed["states"][i]["model.json"] = json.dumps(model).encode()
        self.assertEqual(self.check_replay(changed), "request")
        changed = deepcopy(baseline)
        changed["states"][3]["optimizer.json"] = self.states[1]["optimizer.json"]
        self.assertEqual(self.check_replay(changed), "restart")
        self.assertEqual(self.check_replay(baseline), "matches local trace")
