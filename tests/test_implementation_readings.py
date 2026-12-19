"""Exercise routing is independent of the result of running a chapter check."""

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import validate_implementation_horizons as horizons
from finalize_public_reading_routes import chapter_exercise
from projection_files import ProjectionFiles
from sync_scaffold import write_implementation_horizons
from implementation_readings import EXERCISES, render_exercise
from validate_live_human_view import chapter_reading_errors


class ImplementationReadings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        structure = json.loads((ROOT / "book_structure.json").read_bytes())
        cls.chapters = [c for p in structure["parts"] for c in p["chapters"]]
        cls.registry = json.loads((ROOT / "validation/registry.json").read_bytes())
        cls.chapter = next(c for c in cls.chapters if c["id"] == "the-efficient-asi-hypothesis")

    def example_plans(self):
        future = dict(self.chapter, id="future-case", title="Future | case",
                      minimal_implementation="Collect observations.", beyond_state_of_art="Test transfer.")
        chapters = [self.chapter, future]
        structure = {"parts": [{"title": "Example", "chapters": chapters}]}
        files = ProjectionFiles(write=False)
        write_implementation_horizons(structure, files)
        return structure, chapters, files.outputs[horizons.APPENDIX]

    def test_first_build_and_research_goal_stay_with_their_owner(self):
        structure, chapters, text = self.example_plans()
        owner = self.chapter["id"]
        self.assertLess(text.index(f"#check-{owner}"), text.index(f'id="plan-{owner}"'))
        self.assertEqual(text.count(f"[Return to the exercise](#check-{owner})"), 1)
        self.assertNotIn("#check-future-case", text)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plans.qmd"
            path.write_text(text)
            with patch.object(horizons, "APPENDIX", path):
                self.assertEqual(horizons.validate_appendix(structure, chapters), [])

    def test_missing_minimum_overclaim_and_misdirected_return_are_rejected(self):
        structure, chapters, text = self.example_plans()
        owner = self.chapter["id"]
        changes = [
            ("Collect observations.", ""),
            ("Test transfer.", "Transfer established."),
            ("Chapter `future-case`", f"Chapter `{owner}`"),
            (f"[Return to the exercise](#check-{owner})", "[Return to the exercise](#check-future-case)"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plans.qmd"
            with patch.object(horizons, "APPENDIX", path):
                for before, after in changes:
                    with self.subTest(before=before):
                        self.assertIn(before, text)
                        path.write_text(text.replace(before, after))
                        self.assertTrue(horizons.validate_appendix(structure, chapters))

    def test_published_exercises_resolve_against_one_registry_and_manifest(self):
        current = {c["id"]: c for c in self.chapters}
        self.assertFalse(EXERCISES.keys() - current.keys())
        for owner, entry in EXERCISES.items():
            with self.subTest(owner=owner):
                text = render_exercise(current[owner], self.registry)
                self.assertIn(f"#check-{owner}", text)
                self.assertTrue(entry.question and entry.follow_up)
                if entry.unit_id is not None:
                    unit, = (row for row in self.registry["units"] if row["id"] == entry.unit_id)
                    self.assertTrue((ROOT / "scripts" / unit["script"]).is_file())
                    self.assertIn("python3 scripts/" + unit["script"], text)
                else:
                    self.assertNotIn("python3", text)
                    self.assertIn("by hand", text)

    def test_scope_can_be_revealed_after_an_independent_attempt(self):
        for chapter in self.chapters:
            owner = chapter["id"]
            if owner not in EXERCISES:
                continue
            with self.subTest(owner=owner):
                entry = EXERCISES[owner]
                text = render_exercise(chapter, self.registry)
                before, body = text.split("<details>")
                body, after = body.split("</details>")
                self.assertIn(entry.question, before)
                self.assertIn(entry.follow_up, after)
                self.assertIn(">What can I conclude?</summary>", body)
                self.assertIn(entry.scope, body)
                self.assertNotIn(entry.scope, before)
                self.assertEqual(before.count("python3 scripts/"), int(entry.unit_id is not None))
                self.assertEqual(body.count("python3 scripts/"), int(entry.companion_id is not None))
                if entry.companion_id:
                    unit, = (u for u in self.registry["units"] if u["id"] == entry.companion_id)
                    self.assertTrue((ROOT / "scripts" / unit["script"]).is_file())
                    self.assertIn("python3 scripts/" + unit["script"], body)

    def test_review_companion_as_strictly_as_primary(self):
        owner, entry = next((k, e) for k, e in EXERCISES.items() if e.companion_id)
        chapter = next(c for c in self.chapters if c["id"] == owner)
        units = {u["id"]: u for u in self.registry["units"]}
        primary, companion = units[entry.unit_id], units[entry.companion_id]
        for others in ([], [companion, companion], [dict(companion, script=primary["script"])],
                       [dict(companion, args=["--write"])]):
            with self.assertRaises(ValueError):
                render_exercise(chapter, {"units": [primary, *others]})
        for change in (dict(scope=" "), dict(companion_id=entry.unit_id), dict(unit_id=None)):
            with self.assertRaises(ValueError):
                render_exercise(chapter, self.registry, exercises={owner: entry._replace(**change)})
        output = render_exercise(dict(chapter, title='Test "A" & B'), self.registry)
        self.assertIn('aria-label="What can I conclude? Test &quot;A&quot; &amp; B"', output)

    def test_misdirected_or_changed_command_requires_review(self):
        identity = EXERCISES[self.chapter["id"]].unit_id
        original, = (u for u in self.registry["units"] if u["id"] == identity)
        for rows in ([], [original, original], [dict(original, script="validate_other.py")],
                     [dict(original, args=["--write"])], [dict(original, script="../other.py")]):
            with self.assertRaises(ValueError):
                render_exercise(self.chapter, {"units": rows})

    def test_verification_example_matches_the_recorded_transaction(self):
        chapter = next(c for c in self.chapters if c["id"] == "verification-bandwidth-and-context-adequacy")
        entry = EXERCISES[chapter["id"]]
        command, = (u for u in self.registry["units"] if u["id"] == entry.companion_id)
        record, = (p for p in command["input_artifacts"] if p.startswith(
            "experiments/verification_bandwidth_refinement/results/"))
        result = json.loads((ROOT / record).read_bytes())
        total = len(result["mutation_receipts"])
        self.assertTrue(all(row["rejected"] for row in result["mutation_receipts"]))
        self.assertEqual(total, result["mutation_rejection_count"])
        self.assertEqual(result["support_state_effect"], "none")
        lifecycle = result["lifecycle_mutation_count"]
        routes = total - lifecycle
        theorems = result["lean_theorem_count"]
        first_build = chapter["minimal_implementation"]
        self.assertIn(f"{theorems} Lean theorems", first_build)
        self.assertIn(f"{total} rejected changes include {routes} route cases and {lifecycle} lifecycle cases",
                      first_build)
        assertion = f"{total} rejected mutations across {routes} route and {lifecycle} lifecycle cases"
        self.assertIn(assertion, command["output_assertions"])
        spec, = (row["result_status"] for row in chapter["codex_tests"]
                 if isinstance(row, dict) and command["script"] in row.get("result_status", ""))
        self.assertIn(f"{total}/{total} rejected mutations ({routes} route, {lifecycle} lifecycle)", spec)
        self.assertIn(f"{theorems} Lean theorems", spec)
        self.assertIn("Support effect none", spec)

    def test_future_chapter_does_not_borrow_another_exercise(self):
        chapter = {"id": "future"}
        self.assertEqual("", render_exercise(chapter, self.registry))
        self.assertEqual("<main></main>", chapter_exercise("<main></main>", chapter))

    def test_reading_shortcut_in_previous_chapter_keeps_exercise_guide(self):
        first = {"id": "other", "file": "chapters/source.qmd",
                 "claim_source_mappings": [{"source_id": "book", "author_reading": {"basis": "author_note"}}]}
        owner = self.chapter["id"]
        second = {"id": owner, "file": "chapters/route.qmd"}
        structure = {"parts": [{"chapters": [first, second]}]}
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            (site / "chapters").mkdir()
            (site / "appendices").mkdir()
            (site / "chapters/source.html").write_text(
                '<main><details id="chapter-readings"><a href="../appendices/G_corben_source_corpus.html'
                '#reading-book">Source</a></details></main>')
            (site / "chapters/route.html").write_text(chapter_exercise(
                '<main><h2 id="minimum-viable-implementation" data-anchor-id="minimum-viable-implementation">'
                'First</h2><h2 id="mature-research-target">Later</h2></main>', second))
            (site / "appendices/K_implementation_horizons.html").write_text(
                f'<main><div id="check-{owner}"><a href="../chapters/route.html#minimum-viable-implementation">'
                'First</a><a href="../chapters/route.html#mature-research-target">Later</a></div></main>')
            self.assertEqual([], chapter_reading_errors(site, structure))

    def test_rerender_and_bidirectional_routes(self):
        owner = self.chapter["id"]
        chapter = {"id": owner, "file": "chapters/route.qmd"}
        structure = {"parts": [{"chapters": [chapter]}]}
        first, last = "minimum-viable-implementation", "mature-research-target"
        body = (f'<main><section id="{first}"><h2 data-anchor-id="{first}">Minimum</h2></section>'
                f'<section id="{last}"><h2 data-anchor-id="{last}">Target</h2></section></main>')
        text = chapter_exercise(body, chapter)
        self.assertEqual(text, chapter_exercise(text, chapter))
        for bad in ("", body + body):
            with self.assertRaises(ValueError):
                chapter_exercise(bad, chapter)
        block = (f'<main><div id="check-{owner}"><div><a href="../chapters/route.html#{first}">Try</a>'
                 f'</div><a href="../chapters/route.html#{last}">Test</a></div></main>')
        with tempfile.TemporaryDirectory() as directory:
            site = Path(directory)
            ref = site / "chapters/route.html"
            guide = site / "appendices/K_implementation_horizons.html"
            ref.parent.mkdir()
            guide.parent.mkdir()
            ref.write_text(text)
            guide.write_text(block)
            self.assertEqual([], chapter_reading_errors(site, structure))
            for broken in (block + block, block.replace(first, last), block.replace(owner, "other"),
                           block.replace("route.html", "other.html"), "<main></main>"):
                guide.write_text(broken)
                self.assertTrue(chapter_reading_errors(site, structure))
            guide.write_text(block)
            for broken in (text.replace(owner, "other"), body, text.replace(last, "missing")):
                ref.write_text(broken)
                self.assertTrue(chapter_reading_errors(site, structure))
