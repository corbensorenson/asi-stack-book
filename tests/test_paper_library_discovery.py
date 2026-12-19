"""Check the reading guide without opening any manuscript or intake directory."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import sync_paper_library as library


class PaperDiscoveryTests(unittest.TestCase):
    def test_circle_drafts_keep_downloads_and_reader_routes_separate(self):
        rows = [row for row in library.load_json(library.MANIFEST)["records"]
                if row.get("author_credit") == "Circle Math"]
        self.assertEqual(len(rows), 8)
        self.assertEqual(library.paper_groups(rows), ([], [], rows))
        approved = library.publication_files(rows, {})
        self.assertEqual(sum(name.endswith(".svg") for name in approved), 7)
        self.assertEqual(sum(name.endswith("_references.md") for name in approved), 6)
        for name, (size, digest) in approved.items():
            body = (library.ROOT / name).read_bytes()
            self.assertEqual((len(body), library.digest(body)), (size, digest))
        for row in rows:
            sid = row["source_id"]
            text = (library.ROOT / f"papers/{sid}.qmd").read_text()
            self.assertIn(f"source/{sid}.md", text)
            self.assertIn("Circle Math · local draft", text)
            self.assertNotRegex(text, r"/Users/|\.\./(?:AI_book|sidecars|docs)/|## Editorial handoff")
            self.assertNotIn("Figure asset unavailable", text)
            for asset in row["published_assets"]:
                self.assertIn(asset["path"].removeprefix("papers/"), text)

    def test_circle_assets_cannot_move_between_drafts(self):
        row = dict(source_id="circle_a", author_credit="Circle Math", bytes=1, sha256="0" * 64)
        for path in ("papers/assets/circle_b/figure.svg", "papers/source/circle_b_references.md",
                     "papers/assets/circle_a/other.svg", "papers/assets/circle_a/../figure.svg"):
            row["published_assets"] = [dict(path=path, bytes=1, sha256="1" * 64)]
            with self.subTest(path=path), self.assertRaises(ValueError):
                library.publication_files([row], {})

    def test_lineage_is_not_inferred_from_a_name(self):
        atlas = {"source_id": "answerability_atlas_synthesis", "document_class": "research_paper"}
        derived = {"source_id": "governed_intelligence", "lineage_role": "derived_book_synthesis"}
        original = {"source_id": "synthesis_proposal", "document_class": "research_paper"}
        self.assertEqual(library.paper_groups([atlas, derived, original]), ([original], [derived], [atlas]))

    def test_chapter_assignments_and_explicit_routes_form_a_union(self):
        def chapter(key, ids):
            return dict(id=key, source_ids=ids, title=key, file="chapters/" + key + ".qmd")

        chapters = [chapter("a", ["x"]), chapter("b", ["x"]), chapter("c", []), chapter("d", [])]
        structure = {"parts": [{"chapters": chapters}]}
        record = {"source_id": "x", "chapter_routes": ["b", "c"]}
        self.assertEqual(library.chapter_owners(record, structure), chapters[:3])

    def test_no_manuscript_date_from_catalog_maintenance(self):
        row = dict(source_id="x", title="A & B <chapter>", page="x.qmd",
                   document_class="technical_specification", sha256="0" * 64)
        inventory = {"x": {"updated": "2026-07-31", "layer": "memory_context"}}
        text = library.paper_entries([row], inventory, {"parts": []})
        self.assertIn("A &amp; B &lt;chapter&gt;", text)
        self.assertIn("date unavailable", text)
        self.assertNotIn("2026-07-31", text)
        self.assertIn("No current chapter assignment", text)
        self.assertIn("memory context", text)

    def test_project_credit_cannot_disappear_or_become_a_derived_book_paper(self):
        data = {"schema_version": "asi_stack.paper_library.v1", "records": [
            {"source_id": "answerability_atlas_synthesis", "document_class": "research_paper"}
        ]}
        for fields in ({}, {"author_credit": "Answerability Atlas Project",
                            "lineage_role": "derived_book_synthesis"}):
            with self.subTest(fields=fields):
                data["records"][0].update(fields)
                _, errors = library.validate_manifest(data, {}, {}, {}, {"parts": []})
                self.assertTrue(any("preserve the project credit" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
