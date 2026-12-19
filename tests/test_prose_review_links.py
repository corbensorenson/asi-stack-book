"""Review the subject of a linked claim and preserve the earlier scope decisions."""

import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_claim_atom_registry as claims


def scan(text):
    with patch.object(claims, "canonical_chapter_text", return_value=text):
        return claims.prose_candidates({"id": "demo", "file": "demo.qmd"}, set())


class LinkedProse(unittest.TestCase):
    def test_linked_subject_survives_and_destination_does_not_change_identity(self):
        first, = scan("The [working group](source.md) must record every correction it accepts.")
        self.assertEqual(first["sentence"], "The working group must record every correction it accepts.")
        second, = scan("The [working group](source_(2026).md#note) must record every correction it accepts.")
        self.assertEqual(first, second)
        other, = scan("The [publisher](source.md) must record every correction it accepts.")
        self.assertNotEqual(first["candidate_id"], other["candidate_id"])

    def test_cue_in_visible_words_counts_but_url_alone_does_not(self):
        claim, = scan("A new study [shows a change](./paper.md) in the recorded score.")
        self.assertEqual(claim["cues"], ["shows"])
        self.assertEqual(scan("A new study [reports a change](./shows.md) in the recorded score."), [])

    def test_following_citation_leaves_sentence_complete(self):
        claim, = scan("A replay cannot settle the question of independent transfer. [Details](a.md).")
        self.assertEqual(claim["sentence"], "A replay cannot settle the question of independent transfer.")

    def test_an_earlier_question_does_not_move_the_manifest_reference(self):
        chapter = {"id": "demo", "title": "Review", "file": "demo.qmd"}
        sentence = "A reviewer must be able to recover the original observation."
        before, = scan(sentence)
        question, after = scan("Who should check this result before release?\n\n" + sentence)
        self.assertNotEqual(question["candidate_id"], after["candidate_id"])
        self.assertEqual(before["candidate_id"], after["candidate_id"])
        self.assertNotEqual(before["source"], after["source"])
        for position in (1, 2):
            atom = claims.default_atom(chapter, "prose", position, sentence)
            self.assertEqual(atom["evidence_refs"]["manifest"], "book_structure.json#chapter:demo")
        invariant = claims.default_atom(chapter, "invariant", 2, sentence)
        self.assertEqual(invariant["evidence_refs"]["manifest"], "book_structure.json#chapter:demo/invariant:2")

    def test_synchronization_and_build_limits_retain_distinct_owners(self):
        chapter = "asi-is-a-stack-not-a-model"
        prefix = chapter + ".prose."
        book = "living-book-methodology."
        packet = json.loads((ROOT / f"evidence_quality/claim_reviews/{chapter}.json").read_bytes())
        rows = packet["prose_candidate_dispositions"]
        retired = {item["retired_candidate_id"]: item for item in packet["prose_review_lineage"]}
        for suffix, owner in (("3230238081c0", "invariant.018"), ("b95183464fc6", "invariant.009")):
            previous = retired[prefix + suffix]
            self.assertEqual(previous["preserved_disposition"]["target_atom_id"], book + "mechanism.005")
            successor, = previous["replacement_candidate_ids"]
            self.assertEqual(rows[successor]["target_atom_id"], book + owner)
            self.assertNotIn(prefix + suffix, rows)
        for suffix, target in (("3258c1d971d9", "virtual-context-abi"),
                               ("21db0e0db80d", "benchmark-ratchets-and-anti-goodhart-evidence")):
            self.assertEqual(rows[prefix + suffix]["target_atom_id"], target + ".insufficiency.001")
