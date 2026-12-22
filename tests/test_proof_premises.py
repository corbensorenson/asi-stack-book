"""Replay the three small contracts in docs/proof_adequacy_review.md.

The Python consumers operate on finite records. The companion Lean examples
exercise the model directly. Agreement on examples is a bounded comparison.
"""
from copy import deepcopy
import unittest

from scripts import validate_artifact_reality_refinement as artifact
from scripts import validate_authority_effect_refinement as authority
from scripts import validate_evidence_transition_refinement as evidence


class ProofPremises(unittest.TestCase):
    def test_counting_an_observation_does_not_identify_the_object(self):
        kinds = ["issue", "approve", "dispatch", "effect", "observe", "rollback"]
        rows = [authority.event(k, tick) for tick, k in enumerate(kinds, 1)]
        for row in rows:
            row.update(uses=int(row["time"] <= 4), dispatch_receipt=row["kind"] == "dispatch",
                       effect_receipt=row["time"] >= 4, observer=row["kind"] == "observe",
                       revocation_receipt=False, rollback_exact=row["kind"] == "rollback")
        started, _, _, written = authority.run(rows[:4])
        self.assertTrue(started)
        self.assertEqual((written["effects"], written["observed"]), (1, 0))
        self.assertEqual(written["grant"]["target"], 301)
        completed, _, errors, final = authority.run(rows)
        self.assertTrue(completed, errors)
        self.assertEqual((final["effects"], final["observed"], final["rolled_back"]), (0, 0, True))
        self.assertEqual(final["grant"]["uses"], 0)
        missing = deepcopy(rows)
        missing[4]["observer"] = False
        self.assertEqual(authority.run(missing),
                         (False, 4, ["invalid_or_nonindependent_observation"], written))
        # Scope check. If the model starts comparing observation identity,
        # revisit this example and the stronger inference it could license.
        changed = deepcopy(rows)
        changed[4]["target"] = 302
        self.assertEqual(authority.run(changed), (True, None, [], final))

    def test_claim_routes_depend_on_the_stage_supplied_by_the_caller(self):
        expected = [
            ("requested", "freezeProjections", "acceptProjectionFreeze"),
            ("projectionsFrozen", "bindEvidence", "acceptEvidenceBinding"),
            ("evidenceBound", "recordReview", "acceptReview"),
            ("reviewed", "decide", "acceptDecision"),
            ("decided", "handOff", "acceptHandoff"),
            ("handedOff", "acknowledge", "acceptAcknowledgment"),
        ]
        packet = evidence.packet()
        for stage, event, route in expected:
            state = evidence.state(stage)
            original = deepcopy(state)
            with self.subTest(stage=stage):
                self.assertEqual(evidence.route(stage, event, packet, state), route)
                for edit, refusal in (
                    (dict(support_assignment_requested=True), "rejectAuthorityLeak"),
                    (dict(predicate="different"), "rejectProjectionSubstitution"),
                    (dict(event=state["last_event"]), "rejectEventReplay"),
                ):
                    self.assertEqual(evidence.route(stage, event, packet | edit, state), refusal)
                self.assertEqual(state, original)
        self.assertEqual(evidence.route("projectionsFrozen", "bindEvidence",
                                        packet | dict(synthetic_validation=False),
                                        evidence.state("projectionsFrozen")), "requestSyntheticValidation")

    def test_admission_preserves_identity_and_cannot_assign_support(self):
        events = artifact.canonical_events()
        final, route = artifact.run(events)
        self.assertEqual((route, final["stage"]), ("accept_admission", "admitted"))
        self.assertEqual((final["receipt_count"], final["reality_observation_count"]), (6, 1))
        self.assertEqual((final["support_assignment_count"], final["external_effect_count"]), (0, 0))
        self.assertTrue(artifact.exact_artifact(final, events[0]["packet"]))
        self.assertTrue(artifact.exact_lineage(final, events[0]["packet"]))
        replayed, route = artifact.run(events[:3])
        self.assertEqual(route, "accept_replay_validation")
        changed = deepcopy(events)
        changed[3]["packet"]["independent_cross_check_matched"] = False
        self.assertEqual(artifact.run(changed), (replayed, "request_independent_cross_check"))
        for index, event in enumerate(events):
            prior, _ = artifact.run(events[:index])
            with self.subTest(index=index):
                for field, refusal in (("content_digest", "reject_artifact_substitution"),
                                       ("parent_job_digest", "reject_lineage_substitution")):
                    changed = deepcopy(event)
                    changed["packet"][field] += 1
                    self.assertEqual(artifact.apply_event(deepcopy(prior), changed), (prior, refusal))


class ProofDepthCases(unittest.TestCase):
    def test_planned_empty_and_present_have_distinct_labels(self):
        import sys
        from pathlib import Path
        from unittest.mock import patch
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
        import validate_proof_depth as depth
        rows = depth.classify_theorems()
        present = rows[0].module_path
        missing = "lean/AsiStackProofs/AdjudicatedPersistence.lean"
        report, errors = depth.build_report(rows)
        self.assertFalse(errors)
        line = lambda text, path: next(r for r in text.splitlines() if r.startswith(f"| `{path}` |"))
        self.assertIn("module absent", line(report, missing))
        self.assertNotIn("module absent", line(report, present))
        empty, _ = depth.build_report([row for row in rows if row.module_path != present])
        self.assertIn("zero classified theorems", line(empty, present))
        manifest = depth.load_manifest_rows()
        next(r for r in manifest if r["module_path"] == missing)["status"] = "implemented"
        with patch.object(depth, "load_manifest_rows", return_value=manifest):
            self.assertTrue(any("implemented proof has no module" in e for e in depth.build_report(rows)[1]))
