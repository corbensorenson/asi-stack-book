"""The chapter prompts are editorial challenges, independent of support changes."""

from collections import Counter
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import claim_questions as questions


class ClaimQuestions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        book = json.loads((ROOT / "book_structure.json").read_bytes())
        cls.chapters = [chapter for part in book["parts"] for chapter in part["chapters"]]
        cls.matrix = (ROOT / "appendices/C_claim_evidence_matrix.qmd").read_text(encoding="utf-8")

    def test_every_owner_has_a_distinct_choice_and_check(self):
        items = questions.QUESTIONS
        self.assertEqual({row["id"] for row in self.chapters}, set(items))
        self.assertEqual(len({v.choice for v in items.values()}), len(items))
        self.assertEqual(len({v.question for v in items.values()}), len(items))
        self.assertEqual(set(v.check for v in items.values()),
                         {"Comparison", "Observation", "Source check", "Finite check"})
        for v in items.values():
            self.assertTrue(v.choice.endswith("?") and "?" in v.question)

    def test_published_prompts_resolve_to_the_actual_thesis_and_row(self):
        self.assertIn(questions.render_questions(self.chapters, ROOT), self.matrix)
        for row in self.chapters:
            key = row["id"]
            self.assertEqual(self.matrix.count(questions.challenge_link(key)), 1)
            self.assertIn("{#challenge-" + key + "}", self.matrix)
            self.assertIn(f"(#{key}.core)", self.matrix)
            self.assertIn(f"(../{row['file']}#core-claim)", self.matrix)

    def test_specific_parents_and_chapter_anchors_remain_distinct(self):
        from book_knowledge_graph import claim_citations

        citations = list(claim_citations(lambda name: (ROOT / name).read_bytes()))
        self.assertEqual(7, len(citations))
        self.assertEqual(3, sum(row["chapter_claim"] != row["parent"] for row in citations))
        for row in citations:
            self.assertEqual(1, self.matrix.count("{#" + row["chapter_claim"] + "}"))
            self.assertEqual(row["parent"].split(".")[0] + ".core", row["chapter_claim"])

    def test_new_owner_cannot_inherit_a_neighbors_review(self):
        first = self.chapters[0]
        other = dict(first, id="new-chapter")
        self.assertEqual(questions.challenge_link(other["id"]), "")
        self.assertEqual(questions.render_questions([other, first], ROOT), questions.render_questions([first], ROOT))

    def test_core_label_needs_matching_text_and_id(self):
        changed = dict(self.chapters[0], core_claim="A different thesis.")
        with self.assertRaisesRegex(ValueError, "core text"):
            questions.render_questions([changed], ROOT)
        core = [atom for atom in json.loads((ROOT / questions.SOURCES[0]).read_bytes())["atoms"]
                if atom["role"] == "core"]
        counts = Counter(a["proposition_type"] for a in core)
        for kind, n in counts.items():
            self.assertEqual(self.matrix.count("Main registry · " + kind), n)
        self.assertEqual(self.matrix.count("No core type in the main registry"), len(self.chapters) - len(core))

    def test_matrix_reconciles_canonical_sources_and_transition_relations(self):
        self.assertIn(questions.identity_summary(ROOT), self.matrix)
        graph = json.loads((ROOT / questions.IDENTITIES).read_bytes())
        expected = graph["summary"]["relation_counts"]
        self.assertEqual(Counter(row["primary_relation"] for row in graph["records"]), expected)
        self.assertEqual(len(graph["records"]), sum(expected.values()))

    def test_rejects_stale_totals_wrong_relation_and_missing_parent(self):
        original = Path.read_bytes
        path = ROOT / questions.IDENTITIES
        for change in ("count", "relation", "parent", "sources"):
            graph = json.loads(original(path))
            if change == "count":
                graph["summary"]["canonical_atom_count"] -= 5
            elif change == "relation":
                graph["records"][0]["primary_relation"] = "unsupported"
            elif change == "parent":
                graph["records"][0]["canonical_parent_id"] = "missing"
            else:
                graph["canonical_atom_sources"].pop()
            with self.subTest(change=change), patch.object(
                    Path, "read_bytes", lambda f: json.dumps(graph).encode() if f == path else original(f)):
                with self.assertRaises(ValueError):
                    questions.identity_summary(ROOT)

    def test_producer_inputs_include_both_data_and_editorial_source(self):
        registry = json.loads((ROOT / "validation/registry.json").read_bytes())
        dependencies = {"scripts/claim_questions.py", questions.IDENTITIES, *questions.SOURCES}
        self.assertTrue(dependencies.issubset(registry["required_artifacts"]))
        for script in ("sync_scaffold.py", "validate_dynamic_spine.py"):
            unit, = [unit for unit in registry["units"] if unit["script"] == script]
            self.assertTrue(dependencies.issubset(unit["input_artifacts"]))
        projection, = [row for row in registry["current_projections"]
                       if "appendices/C_claim_evidence_matrix.qmd" in row["outputs"]]
        self.assertTrue(dependencies.issubset(projection["inputs"]))


class DispositionEvidence(unittest.TestCase):
    """The question link is navigation. Only the remaining text describes the gap."""

    @classmethod
    def setUpClass(cls):
        import validate_v1_x_core_claim_dispositions as ledger
        cls.ledger = ledger

    def test_remove_only_the_expected_final_link(self):
        keys = list(questions.QUESTIONS)
        link = questions.challenge_link(keys[0])
        gap = "Read [the study](paper.md) before inferring a change."
        self.assertEqual(self.ledger.gap_text(gap + link, keys[0]), gap)
        for incorrect in [link, gap, gap + questions.challenge_link(keys[1]), gap + link + link, gap + link + " more"]:
            with self.subTest(incorrect=incorrect), self.assertRaises(ValueError):
                self.ledger.gap_text(incorrect, keys[0])

    def test_projection_has_the_current_claim_and_no_navigation_markup(self):
        expected, _, errors = self.ledger.build_expected()
        self.assertFalse(errors)
        chapters = {c["id"]: c for c in self.ledger.flatten_chapters(self.ledger.load_json(self.ledger.STRUCTURE))}
        self.assertCountEqual(chapters, [r["chapter_id"] for r in expected["dispositions"]])
        for record in expected["dispositions"]:
            chapter = chapters[record["chapter_id"]]
            self.assertNotIn("](#challenge-", record["open_gap"])
            self.assertEqual(record["core_claim"], chapter["core_claim"])
            self.assertEqual(record["current_support_state"], chapter["evidence_level"])
            summary = record["current_evidence_summary"]
            if summary.startswith("Source notes available"):
                self.assertIn(f"all {len(chapter['source_ids'])} assigned sources", summary)
                self.assertIn(f"{len(chapter['claim_source_mappings'])} exact claim-level", summary)
            else:
                self.assertIn("Current adjacent local evidence", summary)

    def test_invalid_input_cannot_install_a_new_decision(self):
        import contextlib
        import io
        with patch.object(sys, "argv", ["test", "--write"]), \
             patch.object(self.ledger, "build_expected", return_value=({}, "", ["missing review"])), \
             patch.object(self.ledger, "install", side_effect=AssertionError("wrote on invalid input")), \
             contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
            self.ledger.main()

    def test_input_or_destination_change_rejects_replacement(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder).resolve()
            ledger, report = out / "dispositions.json", out / "report.md"
            ledger.write_text("prior")
            report.write_text("review")
            before = {ledger: ledger.read_bytes(), report: report.read_bytes()}
            with patch.object(self.ledger, "DISPOSITION_LEDGER", ledger), patch.object(self.ledger, "DISPOSITION_REPORT", report):
                with patch.object(self.ledger, "build_expected", return_value=({"changed": True}, "review", [])), \
                     self.assertRaisesRegex(ValueError, "inputs changed"):
                    self.ledger.install({}, "review", before)
                self.assertEqual(ledger.read_text(), "prior")
                report.write_text("concurrent change")
                with patch.object(self.ledger, "build_expected", return_value=({}, "review", [])), \
                     self.assertRaisesRegex(ValueError, "output changed"):
                    self.ledger.install({}, "review", before)
                self.assertEqual(ledger.read_text(), "prior")
                self.assertEqual(report.read_text(), "concurrent change")
                self.assertCountEqual(out.iterdir(), [ledger, report])
