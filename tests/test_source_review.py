import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import book_semantic_diff as review


class SourceReviewTests(unittest.TestCase):
    def reader(self, *, record=None, bibliography=True, assigned=True, duplicate=False):
        row = {"id": "x", "priority": "external_literature", "url": "https://example.org/",
               "published": "2022", "edition_url": "https://example.org/v1", **(record or {})}
        cases = [{"id": "one", "file": "chapters/one.qmd", "source_ids": ["x"] if assigned else [],
                  "claim_source_mappings": [{"source_id": "x", "passage_refs": ["v1#cost"],
                                             "limits": "One case"}] if assigned else []},
                 {"id": "two", "file": "chapters/two.qmd", "source_ids": ["y"]}]
        records = {
            "sources/source_inventory.json": [row, dict(row, id="x" if duplicate else "y")],
            "book_structure.json": {"parts": [{"chapters": cases}]},
            "sources/bibliographic_metadata.json": [{"id": "x", "version_used": "v1"}]
        }
        def read(key):
            self.assertIn(key, records)
            if not bibliography and key == "sources/bibliographic_metadata.json":
                return None
            return json.dumps(records[key]).encode()
        return read

    def compare(self, new, notice=None):
        return review.compare_source("earlier", self.reader(), "worktree", new, "x", notice)

    def test_revised_edition_retains_original_and_excludes_unrelated_chapter(self):
        report = self.compare(self.reader(record={"edition_url": "https://example.org/v2"}))
        self.assertEqual(report["suggested_action"], "review_passage")
        change, = report["changes"]
        self.assertEqual(change["fields"]["edition_url"]["before"], "https://example.org/v1")
        self.assertIn("/blob/earlier/", change["sources"]["before"]["url"])
        self.assertNotIn("url", change["sources"]["after"])
        self.assertEqual(list(report["dependencies"]["after"]), ["one"])
        item = report["dependencies"]["after"]["one"]
        self.assertEqual(item["passage_refs"], ["v1#cost"])
        self.assertEqual(item["mapping"], "/parts/0/chapters/0/claim_source_mappings/0")
        self.assertIn("One case", review.markdown(report))

    def test_event_is_a_prompt_even_when_the_source_files_have_not_changed(self):
        for event in review.SOURCE_NOTICES:
            report = self.compare(self.reader(), event)
            self.assertEqual(report["changes"], [])
            route = "verify_access_and_identity" if event in {"broken-link", "relocation"} else "review_passage"
            self.assertEqual(report["suggested_action"], route)
            self.assertIn("awaits verification", review.markdown(report))
        self.assertEqual(self.compare(self.reader())["suggested_action"], "no_source_change_detected")

    def test_bookkeeping_does_not_settle_an_edition_change(self):
        report = self.compare(self.reader(record={"updated": "2026-01-01"}))
        self.assertEqual(report["suggested_action"], "catalog_date_only")
        moved = self.reader(record={"url": "https://example.org/archive"})
        self.assertEqual(self.compare(moved)["suggested_action"], "verify_access_and_identity")
        self.assertEqual(self.compare(moved, "correction")["suggested_action"], "review_passage")

    def test_removed_assignment_and_missing_metadata_preserve_earlier_route(self):
        report = self.compare(self.reader(assigned=False, bibliography=False))
        self.assertEqual(report["dependencies"]["after"], {})
        self.assertIn("one", report["dependencies"]["before"])
        self.assertEqual(report["missing_registries"]["after"], ["sources/bibliographic_metadata.json"])
        self.assertEqual(report["changes"], [])
        self.assertEqual(report["suggested_action"], "review_passage")

    def test_nonexternal_duplicate_and_unknown_ids_stop_the_comparison(self):
        with self.assertRaisesRegex(ValueError, "author and local"):
            self.compare(self.reader(record={"priority": "must_use"}))
        with self.assertRaisesRegex(ValueError, "Duplicate source"):
            self.compare(self.reader(duplicate=True))
        with self.assertRaisesRegex(ValueError, "No external"):
            review.compare_source("a", self.reader(), "b", self.reader(), "missing")

    def test_related_edition_raises_a_separate_question_but_a_name_alone_does_not(self):
        def read(path):
            raw = json.loads(self.reader()(path))
            if path == "sources/source_inventory.json":
                raw[1]["url"] = "https://example.org/another"
                del raw[1]["edition_url"]
            if path == "sources/bibliographic_metadata.json":
                raw[0]["authors"] = ["A. Example"]
                raw.append({"id": "y", "version_used": "v2", "authors": ["A. Example"]})
            return json.dumps(raw).encode()

        report = review.compare_source("earlier", self.reader(), "worktree", read, "x", "correction")
        self.assertEqual(list(report["dependencies"]["before"]), ["one"])
        self.assertEqual(list(report["related_sources"]["before"]["y"]["chapters"]), ["two"])
        self.assertEqual(report["related_sources"]["after"], {})
        self.assertIn("Other records to inspect", review.markdown(report))
