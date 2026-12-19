"""Keep a suggested reading, a chapter assignment and a reviewed passage distinct."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_chapter_external_grounding_status as grounding
import validate_reflexive_dispatch_trace as router
import validate_external_sota_positioning as positioning
import validate_chapter_packet_contract as packets
import validate_source_notes as notes


class SourceNoteChecks(unittest.TestCase):
    def test_inventory_includes_unassigned_notes_and_missing_requirements_once(self):
        with tempfile.TemporaryDirectory() as work, patch.object(notes, "NOTES_DIR", Path(work)):
            for name in ("README", "_template", "required", "unassigned"):
                (Path(work) / (name + ".md")).touch()
            ids = notes.note_ids({"required", "absent"})
            self.assertEqual(sorted(ids), ["absent", "required", "unassigned"])
            errors = []
            for name in sorted(ids):
                with patch.object(notes, "ROOT", Path(work)):
                    notes.validate_note(name, errors)
            self.assertEqual(1, sum("required`: missing or empty section ## Thesis" in e for e in errors))
            self.assertIn("`absent`: missing absent.md", errors)

    def test_qualified_section_needs_content_outside_examples(self):
        prose = "## Evidence and Limits\n\nMeasured on one device.\n"
        self.assertEqual({"## Evidence"}, notes.populated_sections(prose))
        for text in ("Use ## Evidence below", "### Evidence\nExample", "## Evidence\n\n## Other\nData",
                     "## Evidenceless\nNone", "~~~~\n" + prose + "~~~~", "```md\n" + prose + "```"):
            with self.subTest(text=text):
                self.assertNotIn("## Evidence", notes.populated_sections(text))


class GroundingRoutes(unittest.TestCase):
    def test_review_applies_to_one_assignment_only(self):
        source = "ext_example"
        mapping = {"source_id": source, "passage_review_state": "reviewed", "passage_refs": ["section 3"]}
        chapter = {"id": "alpha", "source_ids": [source], "claim_source_mappings": [mapping]}
        other = {"id": "beta", "source_ids": [], "claim_source_mappings": []}
        self.assertEqual(grounding.assignment_groups(other, [source])["suggested"], [source])
        self.assertEqual(grounding.assignment_groups(chapter, [source])["reviewed"], [source])
        for invalid in ({"passage_refs": []}, {"passage_review_state": "pending"}):
            chapter["claim_source_mappings"] = [{**mapping, **invalid}]
            groups = grounding.assignment_groups(chapter, [source])
            self.assertEqual(groups, {"reviewed": [], "pending": [source], "suggested": []})
        other["claim_source_mappings"] = [mapping]
        with self.assertRaisesRegex(ValueError, "without assignment"):
            grounding.assignment_groups(other, [source])

    def test_placement_counts_each_id_once_and_stops_at_crosswalk(self):
        chapter = ("---\nids: [ext_yaml, ext_both, ext_table]\n---\n"
                   "Compare ext_both and ext_text.\n  | ext_table | ext_both |\n"
                   "## Source crosswalk\n\next_later\n")
        self.assertEqual(positioning.id_locations(chapter),
                         ({"ext_text", "ext_both"}, {"ext_table"}, {"ext_yaml"}))

    def test_same_source_twice_is_one_pair(self):
        mapping = {"source_id": "x", "passage_review_state": "complete", "passage_refs": ["page 5"]}
        chapter = {"source_ids": ["x"], "claim_source_mappings": [mapping, mapping]}
        groups = grounding.assignment_groups(chapter, ["x", "x", "y"])
        self.assertEqual(groups, {"reviewed": ["x"], "pending": [], "suggested": ["y"]})

    def test_index_matches_manifest_and_inventory_in_both_directions(self):
        inventory = grounding.read_json(grounding.INVENTORY)
        chapters = grounding.flatten_chapters(grounding.read_json(grounding.STRUCTURE))
        sources = {item["id"] for item in inventory if item.get("priority") == "external_literature"}
        active = {chapter["id"] for chapter in chapters}
        assignments = {(c["id"], s) for c in chapters for s in c["source_ids"] if s in sources}
        targets = {(c, item["id"]) for item in inventory if item["id"] in sources
                   for c in item["chapter_targets"] if c in active}
        rows = grounding.build_rows()
        pairs = [(row["chapter_id"], s) for row in rows for key in ("reviewed", "pending", "suggested")
                 for s in row[key]]
        self.assertCountEqual(pairs, assignments | targets)
        self.assertEqual({(row["chapter_id"], s) for row in rows for s in row["suggested"]},
                         targets - assignments)


class ChapterCounterarguments(unittest.TestCase):
    def test_both_quotes_and_context_must_survive(self):
        readings = json.loads(packets.READINGS.read_bytes())
        active = packets.chapters(json.loads(packets.MANIFEST.read_bytes()))
        sections = {c["id"]: packets.reading_section((packets.ROOT / c["file"]).read_text(), readings[c["id"]])
                    for c in active if c["id"] in readings}
        self.assertCountEqual(readings, [chapter["id"] for chapter in active])
        for chapter, record in readings.items():
            with self.subTest(chapter=chapter):
                section = sections[chapter]
                self.assertFalse(packets.check_reading(section, record))
                self.assertTrue(packets.check_reading(section + " Withdraw this argument.", record))
                for field in ("alternative", "discriminator"):
                    self.assertTrue(packets.check_reading(section, {**record, field: "A spurious extra passage."}))
                same = {**record, "alternative": record["discriminator"]}
                self.assertTrue(packets.check_reading(section, same))

    def test_every_question_reaches_the_corresponding_claim_and_challenge(self):
        guide = packets.build_report()
        matrix = (packets.ROOT / "appendices/C_claim_evidence_matrix.qmd").read_text()
        chapters = packets.chapters(json.loads(packets.MANIFEST.read_bytes()))
        readings = json.loads(packets.READINGS.read_bytes())
        self.assertEqual(len({r["reading"] for r in readings.values()}), len(chapters))
        for chapter in chapters:
            key = chapter["id"]
            with self.subTest(chapter=key):
                prefix = f"| [{chapter['title']}](../{chapter['file']}#"
                matches = [line for line in guide.splitlines() if line.startswith(prefix)]
                self.assertEqual(len(matches), 1)
                self.assertEqual(matches[0].count("|"), 4)
                self.assertIn(readings[key]["reading"], matches[0])
                for target in (key + ".core", "challenge-" + key):
                    self.assertIn(f"(../appendices/C_claim_evidence_matrix.qmd#{target})", matches[0])
                    self.assertEqual(matrix.count("{#" + target + "}"), 1)

    def test_objection_binding_cannot_cross_or_duplicate_headings(self):
        record = {"section": "Strongest objection"}
        for prefix in ("##", "###"):
            text = f"{prefix} Strongest objection\nInside.\n### Other\nOutside."
            with self.subTest(prefix=prefix):
                self.assertEqual(packets.reading_section(text, record).strip(), "Inside.")
                with self.assertRaisesRegex(ValueError, "unambiguous"):
                    packets.reading_section(text + "\n" + text, record)
        with self.assertRaises(ValueError):
            packets.reading_section(text, {"section": "Summary"})

    def test_lexical_cue_cannot_cover_a_changed_reading(self):
        target = next(c for c in packets.chapters(json.loads(packets.MANIFEST.read_bytes()))
                      if packets.audit(c, {}) == ([], "wording cue only"))
        errors, route = packets.audit(target, {target["id"]: {}})
        self.assertTrue(errors)
        self.assertEqual(route, "paired excerpts")


class DispatchCitation(unittest.TestCase):
    metadata = '---\nprimary_sources:\n  - "reflexive_router_whitepaper"\n---\n'
    paragraph = "Sorenson’s *Reflexive Router* describes [dispatch](../papers/reflexive_router_whitepaper.html#path)."

    def test_attribution_in_prose_and_metadata(self):
        self.assertFalse(router.citation_errors(self.metadata + self.paragraph, {"path"}))
        for body in ("| " + self.paragraph + " |", "<!-- " + self.paragraph + " -->",
                     "```md\n" + self.paragraph + "\n```", self.paragraph.replace("#path", "#gone"),
                     self.paragraph.replace("Reflexive Router", "An unrelated paper")):
            with self.subTest(body=body):
                self.assertTrue(router.citation_errors(self.metadata + body, {"path"}))
        self.assertTrue(router.citation_errors(self.metadata.replace("primary_sources", "notes")
                                               + self.paragraph, {"path"}))

    def test_second_section_is_a_different_target(self):
        headings = "### 4.10 Action Understanding Router\n### 11.3 Action Understanding Router"
        self.assertEqual(router.paper_sections(headings),
                         {"action-understanding-router", "action-understanding-router-1"})
