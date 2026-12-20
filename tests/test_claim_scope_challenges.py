"""Reviewing a disputed inference must preserve the decision and the outstanding work."""

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest

import jsonschema

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_claim_atom_registry as build
import validate_claim_atom_registry as validate


def load(path):
    return json.loads((ROOT / path).read_bytes())


class ScopeChallenge(unittest.TestCase):
    def test_registry_stays_lossless_and_diffable_under_github_warning_size(self):
        raw = build.REGISTRY.read_bytes()
        registry = json.loads(raw)
        self.assertLess(len(raw), 50 * 1024 * 1024)
        self.assertEqual(build.dump_registry(registry).encode(), raw)
        lines = raw.split(b'"atoms": [\n', 1)[1].split(b'\n]', 1)[0].split(b'\n')
        self.assertEqual(len(lines), len(registry["atoms"]))
        for line, atom in zip(lines, registry["atoms"]):
            self.assertEqual(json.loads(line.rstrip(b",")), atom)

    @classmethod
    def setUpClass(cls):
        cls.chapter = "circle-calculus-and-proof-carrying-ai-contracts"
        cls.path = f"evidence_quality/claim_reviews/{cls.chapter}.json"
        cls.atoms = {row["atom_id"]: row for row in load("evidence_quality/claim_atom_registry.json")["atoms"]
                     if row["chapter_id"] == cls.chapter}
        cls.schema = jsonschema.Draft202012Validator(load("schemas/claim_chapter_review.schema.json"))

    def setUp(self):
        self.packet = load(self.path)
        self.item, = [item for item in self.packet["scope_challenges"]
                      if item["id"] == "circle-replay-and-transport"]
        self.references = validate.challenge_transitions({self.path: self.packet})

    def problems(self):
        return validate.challenge_errors(self.packet, self.atoms, self.references)

    def test_preserves_bounded_support_and_objection(self):
        before = deepcopy(self.packet)
        self.schema.validate(self.packet)
        self.assertFalse(self.problems())
        atom = self.atoms[self.item["atom_id"]]
        self.assertEqual(atom["support_state"], "prototype-backed")
        self.assertEqual(self.atoms[self.chapter + ".core"]["support_state"], "argument")
        text = "\n".join(build.render_challenges(self.packet["scope_challenges"]))
        dossier = (ROOT / f"evidence_quality/claim_dossiers/{self.chapter}.md").read_text()
        self.assertIn(text, dossier)
        for field in ("objection", "accepted_scope", "decision", "revisit", "origin", "owner",
                      "missing_evidence", "reviewer_scope", "transition_path"):
            self.assertIn(self.item[field], text)
        self.assertEqual(before, self.packet)

    def test_cannot_substitute_earlier_subclaim_or_unrelated_owner(self):
        old = "evidence_transitions/v1_0_measured/circle_external_rope_receipt_prototype_backed.json"
        self.item["transition_path"] = old
        self.references = validate.challenge_transitions({self.path: self.packet})
        decision, digest = self.references[old]
        self.item.update(transition_sha256=digest, transition_id=decision["transition_id"])
        self.assertNotEqual(decision["claim_id"], self.item["atom_id"])
        self.assertTrue(self.problems())
        self.item["owner"] = "another-chapter"
        self.assertTrue(any("owner" in msg for msg in self.problems()))

    def test_invalid_references_report_a_problem(self):
        for items in (None, [None], [{"id": []}], [dict(self.item, transition_path=[])],
                      [dict(self.item, atom_id={})], [dict(self.item, objection=None)]):
            packet = dict(self.packet, scope_challenges=items)
            references = validate.challenge_transitions({self.path: packet})
            self.assertTrue(validate.challenge_errors(packet, self.atoms, references))

    def test_changed_text_or_decision_forces_review(self):
        for field in ("transition_sha256", "proposition_sha256", "transition_id", "transition_path",
                      "support_state_effect", "atom_id", "owner"):
            with self.subTest(field=field):
                prior = self.item[field]
                self.item[field] = "changed"
                self.assertTrue(self.problems())
                self.item[field] = prior
        for field in ("claim_id", "new_support_state", "review_status", "transition_validity_state"):
            with self.subTest(field=field):
                changed = deepcopy(self.references)
                decision, _ = changed[self.item["transition_path"]]
                decision[field] = "changed"
                self.assertTrue(validate.challenge_errors(self.packet, self.atoms, changed))

    def test_cannot_erase_the_counterclaim_or_dependency_boundary(self):
        for field in ("objection", "accepted_scope", "decision", "revisit", "origin",
                      "reviewer_scope", "missing_evidence"):
            changed = deepcopy(self.packet)
            changed["scope_challenges"][0][field] = ""
            self.assertFalse(self.schema.is_valid(changed))
            self.assertTrue(validate.challenge_errors(changed, self.atoms, self.references))
        self.packet["scope_challenges"].append(deepcopy(self.item))
        self.assertTrue(self.problems())
