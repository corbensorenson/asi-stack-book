"""Exercise the article check independently of manifest hashes and word counts."""

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts import build_x_article_manifest as builder
from scripts.synopsis_sources import source_paths
from scripts.validate_x_article_synopsis import BASE, ROOT, errors, evidence_errors, load


class SynopsisEvidence(unittest.TestCase):
    def setUp(self):
        self.article = (BASE / "asi_stack_synopsis.md").read_text(encoding="utf-8")
        self.claims = load(BASE / "claim_crosswalk.json")["claims"]
        self.book = load(ROOT / "book_structure.json")
        self.vectors = load(ROOT / "evidence_quality/core_claim_vectors.json")["vectors"]
        self.review = load(ROOT / "experiments/p7_book_evidence_reconciliation/result.json")

    def check(self):
        return evidence_errors(self.article, self.claims, self.book, self.vectors, self.review)

    def test_local_source(self):
        self.assertEqual(self.check(), [])

    def test_review_is_located_by_marker_even_after_rephrasing(self):
        self.article = self.article.replace("The frozen review covered", "The original review included")
        self.assertEqual(self.check(), [])

    def test_missing_or_changed_source_requires_review(self):
        manifest = load(BASE / "manifest.json")
        key = next(k for k in manifest["bound_inputs"] if k.startswith("citation/experiments/"))
        manifest["bound_inputs"][key]["sha256"] = "0" * 64
        self.assertIn("stale or missing bound input: " + key, errors(manifest))
        del manifest["bound_inputs"][key]
        self.assertIn("bound inputs must cover exactly the current synopsis sources", errors(manifest))

    def test_planner_selects_every_cited_file_including_same_name_results(self):
        with patch.object(sys, "path", [str(ROOT / "scripts"), *sys.path]):
            from validation_projection_plan import projection_owners
            registry = load(ROOT / "validation/registry.json")
            row, = (item for item in registry["current_projections"] if item["id"] == "x-local-manifest")
            owner, = projection_owners({"current_projections": [row]}, ROOT)
        sources = {path for claim in self.claims for path in claim["artifacts"]}
        self.assertTrue(sources.issubset(owner["inputs"]))
        self.assertTrue(sources.issubset(source_paths(self.claims).values()))
        self.assertEqual(owner["mode"], "review_required")

    def test_crosswalk_cannot_name_files_outside_the_project(self):
        for name in ("../other.json", "experiments/../../other.json", "/tmp/other.json", "docs/*.md"):
            with self.subTest(path=name), self.assertRaises(ValueError):
                source_paths([dict(self.claims[0], artifacts=[name])])

    def test_historical_chapter_count_in_current_text(self):
        self.article = self.article.replace(f"has {len(self.vectors)} chapters", "has 80 chapters")
        self.assertIn("XA-20 article", " ".join(self.check()))

    def test_wrong_labels_even_when_all_numbers_are_intact(self):
        self.article = self.article.replace("remained blocked", "were narrowed")
        self.assertIn("XA-20 article", " ".join(self.check()))

    def test_crosswalk_cannot_reuse_the_frozen_count(self):
        row = next(row for row in self.claims if row["id"] == "XA-20")
        row["summary"] = row["summary"].replace(
            f"{len(self.vectors)} current", f"{self.review['chapter_count']} current"
        )
        self.assertIn("XA-20 crosswalk", " ".join(self.check()))

    def test_another_existing_thesis_is_still_the_wrong_target(self):
        self.claims[0]["claim_atom_id"] = self.claims[1]["claim_atom_id"]
        self.assertIn("XA-01", " ".join(self.check()))

    def test_duplicate_vectors_do_not_preserve_coverage(self):
        self.vectors[1] = self.vectors[0]
        self.assertIn("one to one", " ".join(self.check()))

    def test_unreported_change_in_standing(self):
        self.vectors[0]["summary_support_state"] = "prototype-backed"
        self.assertIn("standing", " ".join(self.check()))

    def test_frozen_dispositions_must_balance(self):
        self.review["atom_count"] += 1
        self.assertIn("frozen dispositions", " ".join(self.check()))


class SynopsisInstallation(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name).resolve() / "manifest.json"
        self.previous = b'{"older": true}\n'
        self.path.write_bytes(self.previous)

    def assert_preserved(self):
        self.assertEqual(self.path.read_bytes(), self.previous)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_read_only_then_install_then_no_op(self):
        with self.assertRaisesRegex(SystemExit, "stale"):
            builder.refresh(self.path, check=True)
        self.assert_preserved()
        builder.refresh(self.path, check=False)
        self.assertEqual(self.path.read_bytes(), (BASE / "manifest.json").read_bytes())
        with patch.object(builder, "build", wraps=builder.build) as build:
            builder.refresh(self.path, check=False)
            self.assertEqual(build.call_count, 1)

    def test_rehashed_but_wrong_crosswalk_cannot_replace_previous(self):
        crosswalk = load(BASE / "claim_crosswalk.json")
        crosswalk["claims"][0]["book_anchor"] = crosswalk["claims"][1]["book_anchor"]
        with patch("scripts.validate_x_article_synopsis.load", side_effect=lambda path:
                   crosswalk if path == BASE / "claim_crosswalk.json" else load(path)):
            with self.assertRaisesRegex(ValueError, "XA-01"):
                builder.refresh(self.path, check=False)
        self.assert_preserved()

    def test_drift_during_staging_keeps_old_manifest(self):
        value = builder.build()
        changed = json.loads(json.dumps(value))
        changed["article"]["visible_word_count"] += 1
        with patch.object(builder, "build", side_effect=[value, changed]):
            with self.assertRaisesRegex(ValueError, "inputs changed"):
                builder.refresh(self.path, check=False)
        self.assert_preserved()
