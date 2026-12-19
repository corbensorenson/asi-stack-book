"""Check preview custody independently of generated text templates."""

import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from projection_files import ProjectionFiles
import sync_scaffold


class ReportInstallationTests(unittest.TestCase):
    def setUp(self):
        import validate_proof_depth as depth
        import audit_reader_continuity as continuity
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.report = self.root / "report.md"
        self.report.write_text("prior")
        self.depth, self.continuity = depth, continuity
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.enterContext(contextlib.redirect_stderr(io.StringIO()))
        self.enterContext(patch.multiple(depth, ROOT=self.root, REPORT=self.report, LEAN_DIR=self.root,
                                         MANIFEST=self.root / "manifest.json"))
        self.enterContext(patch.multiple(continuity, ROOT=self.root, DEFAULT_REPORT=self.report))
        self.enterContext(patch.object(sys, "argv", ["check", "--write"]))

    def test_failed_proof_depth_never_installs_error_report(self):
        with patch.object(self.depth, "build_report", return_value=("invalid", ["bad evidence"])), \
             self.assertRaises(SystemExit):
            self.depth.main()
        self.assertEqual("prior", self.report.read_text())

    def test_proof_depth_detects_changed_inputs_and_prior_output(self):
        for path in (self.depth.MANIFEST, self.report):
            def change(_):
                path.write_text("newer")
                return "stale calculation", []
            with patch.object(self.depth, "build_report", side_effect=change), self.assertRaises(SystemExit):
                self.depth.main()
            self.assertEqual("newer" if path == self.report else "prior", self.report.read_text())

    def test_proof_depth_classifies_once_and_preserves_noop(self):
        with patch.object(self.depth, "build_report", return_value=("valid", [])), \
             patch.object(self.depth, "classify_theorems", return_value=[]) as classify:
            self.depth.main()
            classify.assert_called_once_with()
            self.assertEqual("valid", self.report.read_text())
            stat = self.report.stat()
            self.depth.main()
            self.assertEqual(stat.st_ino, self.report.stat().st_ino)
            self.assertEqual(stat.st_mtime_ns, self.report.stat().st_mtime_ns)

    def test_reader_rechecks_inputs_at_install_and_rolls_back_late_change(self):
        owner = self.continuity

        @contextlib.contextmanager
        def workspace(*args, **kwargs):
            def verify():
                if self.report.read_text() != "prior":
                    raise ValueError("source changed after swap")
            yield self.root, {}, {}, verify

        original = self.report.stat()
        with patch.object(owner.build_reader_edition, "checked_workspace", workspace), \
             patch.object(owner, "analyze_reader_source", return_value={}) as analyze, \
             patch.object(owner, "render_report", return_value="\n".join(owner.REQUIRED_REPORT_PHRASES)), \
             self.assertRaisesRegex(ValueError, "source changed after swap"):
            owner.build_audit(write=True)
        analyze.assert_called_once()
        self.assertEqual("prior", self.report.read_text())
        self.assertEqual(original.st_ino, self.report.stat().st_ino)
        self.assertFalse((self.root / "build/.reader-continuity-incomplete").exists())


class ReaderEvidenceLimits(unittest.TestCase):
    def test_limits_survive_reflow_and_new_examples(self):
        from validate_human_reader_current import READER_LIMITS, EDITION, evidence_limit_errors

        for unit, (heading, limit) in READER_LIMITS.items():
            path, = (EDITION / "chapters").glob(f"{unit}-*.qmd")
            with self.subTest(unit=unit):
                self.assertEqual([], evidence_limit_errors(unit, path.read_text()))
                revised = f"## {heading}\nTry a different case.\n\n" + limit.replace(" ", "\n")
                self.assertEqual([], evidence_limit_errors(unit, revised))

    def test_a_caveat_elsewhere_cannot_justify_a_local_claim(self):
        from validate_human_reader_current import READER_LIMITS, evidence_limit_errors

        for unit, (heading, limit) in READER_LIMITS.items():
            opposite = limit.replace("cannot", "can").replace("does not", "does")
            self.assertNotEqual(opposite, limit)
            for case in ("", opposite, "<!-- " + limit + " -->", "```\n" + limit + "\n```",
                         "## Under different assumptions\n" + limit, "It is false that " + limit):
                with self.subTest(unit=unit, case=case):
                    self.assertTrue(evidence_limit_errors(unit, f"## {heading}\n{case}"))


class DiagramReadings(unittest.TestCase):
    def setUp(self):
        from finalize_public_reading_routes import diagram_readings
        self.render = diagram_readings
        self.source = (
            '<div>\n<pre class="mermaid mermaid-js">flowchart TD\n'
            '  accTitle: A &amp; B\n  accDescr: Hold if x &lt; 2.\n'
            '  A --&gt; B\n</pre>\n</div>'
        )

    def test_no_script_text_rebuilt_from_the_diagram(self):
        result = self.render(self.source * 2)
        self.assertEqual(result.count('class="asi-diagram-text"'), 2)
        self.assertEqual(result.count("<summary>Diagram in words · A &amp; B</summary>"), 2)
        self.assertEqual(result.count("<p>Hold if x &lt; 2.</p>"), 2)
        self.assertEqual(self.render(result), result)
        self.assertEqual(self.render(result.replace("Hold if x", "Old wording", 1)), result)

    def test_escapes_text_and_leaves_ordinary_code_unchanged(self):
        ordinary = "<div><pre>flowchart</pre></div>"
        self.assertEqual(self.render(ordinary), ordinary)
        value = self.render(self.source.replace("Hold if x", "&lt;b&gt;"))
        self.assertIn("<p>&lt;b&gt; &lt; 2.</p>", value)
        self.assertNotIn("<b>", value)

    def test_changed_markup_and_missing_or_duplicate_descriptions_fail(self):
        for altered in (
            self.source.replace("<div>", "<article>"),
            self.source.replace("accDescr:", "caption:"),
            self.source.replace("accTitle:", "accTitle: First\naccTitle:"),
            self.source.replace("A &amp; B", " "),
        ):
            with self.subTest(text=altered), self.assertRaises(ValueError):
                self.render(altered)

    def test_agent_gets_the_reading_once_and_keeps_nearby_examples(self):
        from agent_reading import PassageParser
        parser = PassageParser(["example"])
        parser.feed(
            '<main><section id="example">' + self.render(self.source)
            + '<pre>Keep the calculation</pre></section></main>'
        )
        passage = parser.records["example"][0]
        self.assertEqual(passage.count("Hold if x < 2."), 1)
        self.assertIn("A & B", passage)
        self.assertIn("Keep the calculation", passage)
        self.assertNotIn("flowchart TD", passage)


class CurrentEditionDestinations(unittest.TestCase):
    def setUp(self):
        from finalize_public_reading_routes import edition_link
        self.project = edition_link
        self.page = '<main><header id="title-block-header">Decision</header><section id="trace"></section></main>'
        self.route = dict(chapter_id="owner", technical_path="chapters/owner.html",
                          reader_path="chapters/unit-02.html")
        self.pair = dict(technical="chapters/owner.html#trace", reader="reader/chapters/unit-01.html#example")

    def test_static_unit_and_exact_passage_can_differ(self):
        from html import unescape

        other = dict(technical="chapters/other.html#trace", reader="reader/chapters/unit-03.html#other")
        page = self.project(self.page, self.route, [other, self.pair])
        self.assertIn('href="../reader/chapters/unit-02.html"', page)
        self.assertIn('{"trace":"reader/chapters/unit-01.html#example"}', unescape(page))
        self.assertNotIn("unit-03", page)
        self.assertEqual(self.project(page, self.route, [self.pair]), page)

    def test_remap_replaces_both_old_destinations(self):
        page = self.project(self.page, self.route, [self.pair])
        updated = dict(self.route, reader_path="chapters/unit-04.html")
        page = self.project(page, updated, [])
        self.assertNotIn("unit-01", page)
        self.assertNotIn("unit-02", page)
        self.assertEqual(page.count("unit-04"), 1)

    def test_reject_ambiguous_or_incomplete_readings(self):
        for pairs in ([self.pair, self.pair], [dict(self.pair, reader="chapters/unrelated.html")],
                      [dict(self.pair, technical="chapters/owner.html")]):
            with self.subTest(pairs=pairs), self.assertRaises(ValueError):
                self.project(self.page, self.route, pairs)
        with self.assertRaises(ValueError):
            self.project("<main></main>", self.route, [])


class ReaderReferenceLinks(unittest.TestCase):
    def test_selection_and_omitted_sections(self):
        import build_reader_edition as reader

        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp)
            output = source / "edition"
            for folder in (source, output):
                (folder / "chapters").mkdir(parents=True)
            chapter = output / "chapters/one.qmd"
            other = output / "chapters/two.qmd"
            original = "## Results\n\n### Extra detail {#extra}\n"
            (source / "chapters/two.qmd").write_text(original)
            (source / "chapters/one.qmd").write_text("## Technical notes\n")
            other.write_text("## Results\n")
            manuscript = ("[Local](two.qmd#results) and [more\ndetail](two.qmd#extra).\n"
                          "[Separate](#technical-notes) and [typo](#technical-note).\n"
                          "[Index](../products/index.html?mode=one#claim).\n")
            untouched = ("\n`[Example](#technical-notes)` and ![Picture](../products/figure.png)\n\n"
                         "~~~md\n[Example](two.qmd#extra)\n~~~\n"
                         "[Other](https://example.org/two.qmd#extra)\n")
            site = "https://example.org/book/"
            with patch.object(reader, "ROOT", source):
                chapter.write_text(manuscript + untouched)
                self.assertEqual(reader.route_reader_links(output, site), 3)
                text = chapter.read_text()
                self.assertIn("[Local](two.qmd#results)", text)
                self.assertIn(f"[more\ndetail]({site}chapters/two.html#extra)", text)
                self.assertIn(f"[Separate]({site}chapters/one.html#technical-notes)", text)
                self.assertIn("[typo](#technical-note)", text)
                self.assertIn(f"[Index]({site}products/index.html?mode=one#claim)", text)
                self.assertTrue(text.endswith(untouched))
                self.assertEqual(reader.route_reader_links(output, site), 0)
                other.unlink()
                self.assertEqual(reader.route_reader_links(output, site), 1)
                self.assertIn(f"[Local]({site}chapters/two.html#results)", chapter.read_text())
                other.write_text(original)
                chapter.write_text(manuscript)
                self.assertEqual(reader.route_reader_links(output, site), 2)
                self.assertIn("[more\ndetail](two.qmd#extra)", chapter.read_text())


class SourceBylines(unittest.TestCase):
    def test_short_credit_compares_first_author_only(self):
        from validate_source_appendices import byline_errors

        metadata = [{"id": "study", "authors": ["Díaz, María", "Jones, Alex"]}]
        for label in ("Diaz et al. (2020)", "María Díaz et al. (2020)", "Díaz, María et al. (2020)"):
            row = {"id": "study", "citation_label": label}
            self.assertEqual([], byline_errors([row], metadata))
        for label in ("Jones et al. (2020)", "Día et al. (2020)"):
            row = {"id": "study", "citation_label": label}
            error, = byline_errors([row], metadata)
            self.assertIn("study", error)
            self.assertIn("Díaz", error)

    def test_short_credit_requires_a_usable_author_list_for_this_work(self):
        from validate_source_appendices import byline_errors

        row = {"id": "study", "citation_label": "Jones et al. (2020)"}
        other = {"id": "other", "authors": ["Jones", "Diaz"]}
        for names in (None, [], ["Jones"], "Jones", ["Jones", " "], ["Jones", None]):
            with self.subTest(names=names):
                error, = byline_errors([row], [other, {"id": "study", "authors": names}])
                self.assertIn("study", error)
        self.assertTrue(byline_errors([row], [other]))
        self.assertEqual([], byline_errors([dict(row, citation_label="Manual (2020)")], []))

    def test_explicit_list_and_note_credit_can_disagree_independently(self):
        from validate_source_appendices import byline_errors
        authors = [{"id": "study", "authors": ["Díaz, María", "Jones, Alex", "Fong, Lee"]}]
        row = {"id": "study", "citation_label": "Diaz, Jones, and Fong (2020)"}
        note = "| Authors / date | María Díaz et al.; Journal; 2020 |"
        self.assertEqual([], byline_errors([row], authors, notes={"study": note}))
        for label in ["Jones and Fong (2020)", "Díaz, Fong, and Jones (2020)"]:
            error, = byline_errors([dict(row, citation_label=label)], authors)
            self.assertIn("catalog", error)
        bad = note.replace("María Díaz", "Lee Fong")
        issue, = byline_errors([row], authors, notes={"study": bad})
        self.assertIn("source note", issue)
        pair = [{"id": "study", "authors": authors[0]["authors"][:2]}]
        self.assertEqual([], byline_errors([dict(row, citation_label="Díaz and Jones (2020)")], pair))
        self.assertTrue(byline_errors([dict(row, citation_label="Díaz and Fong (2020)")], pair))

    def test_expanded_given_name_requires_the_family_and_initials(self):
        from validate_source_appendices import byline_errors
        authors = [{"id": "study", "authors": ["Saltzer, J. H.", "Reed, D. P.", "Clark, D. D."]}]
        label = "Jerome H. Saltzer, David P. Reed, and David D. Clark (1984)"
        row = {"id": "study", "citation_label": label}
        self.assertEqual([], byline_errors([row], authors))
        for wrong in ["George H. Saltzer", "Jerome H. Smith", "Jerome H."]:
            bad = dict(row, citation_label=label.replace("Jerome H. Saltzer", wrong))
            self.assertTrue(byline_errors([bad], authors))

    def test_conflicting_byline_cannot_be_hidden_by_record_order(self):
        from validate_source_appendices import byline_errors

        row = {"id": "study", "citation_label": "Jones et al. (2020)"}
        first = {"id": "study", "authors": ["Jones", "Diaz"]}
        other = {"id": "study", "authors": ["Diaz", "Jones"]}
        for entries in ([first, other], [other, first]):
            self.assertTrue(any("duplicate" in e for e in byline_errors([row], entries)))


class SourceTotalsTests(unittest.TestCase):
    def test_review_count_requires_a_passage_and_an_accepted_state(self):
        from validate_source_evidence_audit import traceability_counts

        mapping = {"source_id": "first", "passage_review_state": "reviewed"}
        chapters = [{"source_ids": ["first", "second"], "claim_source_mappings": [mapping]}]
        self.assertEqual(traceability_counts(chapters), (2, 1, 0))
        mapping["passage_refs"] = ["sources/source_notes/first.md:7-9"]
        self.assertEqual(traceability_counts(chapters), (2, 1, 1))
        mapping["passage_review_state"] = "pending"
        self.assertEqual(traceability_counts(chapters), (2, 1, 0))
        chapters[0]["claim_source_mappings"].clear()
        self.assertEqual(traceability_counts(chapters), (2, 0, 0))

    def test_snapshot_write_refuses_a_stale_audit_before_replacing_the_page(self):
        import json
        import validate_v1_status_snapshot as snapshot

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            audit = root / "docs/source_evidence_audit.md"
            audit.parent.mkdir()
            status = root / "docs/v1_0_candidate_status.md"
            status.write_text("keep this page")
            chapter = {"source_ids": ["first"], "claim_source_mappings": []}
            (root / "book_structure.json").write_text(json.dumps({"parts": [{"chapters": [chapter]}]}))
            with patch.object(snapshot, "ROOT", root), patch.object(snapshot, "STATUS", status), \
                    patch.object(sys, "argv", ["snapshot", "--write"]):
                for counts in (None, (2, 0, 0), (1, 1, 0), (1, 0, 1)):
                    if counts:
                        audit.write_text(f"| Assigned source/chapter pairs | {counts[0]} |\n"
                                         f"| Exact claim-source mappings | {counts[1]} |\n"
                                         f"| Passage-reviewed mappings recorded | {counts[2]} |\n")
                    output = io.StringIO()
                    with self.subTest(counts=counts), contextlib.redirect_stdout(output), self.assertRaises(SystemExit):
                        snapshot.main()
                    self.assertIn("validate_source_evidence_audit.py --write", output.getvalue())
                    self.assertEqual(status.read_text(), "keep this page")


class PassageCorrectionTests(unittest.TestCase):
    def setUp(self):
        self.entry = {
            "source_id": "ext_study", "passage_review_state": "reviewed",
            "passage_refs": ["https://arxiv.org/pdf/1234.23456v2#page=2"],
            "passage_review_note": "Test whether order matters.",
            "passage_correction": {
                "previous_revision": "a" * 40, "checked_on": "2026-12-11",
                "previous_refs": ["sources/source_notes/ext_study.md:2-97"],
                "location": "v2, PDF p. 2", "basis": "paper",
                "finding": "The outcome changed when inputs moved.",
            },
        }
        self.inventory = {"id": "ext_study", "priority": "external_literature", "arxiv_id": "1234.23456"}
        self.notes = {"ext_study": "One\nTwo\n"}

    def test_previous_paper_locations_keep_their_identity_and_precision(self):
        from validate_source_evidence_audit import correction_errors, earlier_location

        prior = self.entry["passage_correction"]
        for ref in ("arXiv:1234.23456, Abstract and memory architecture sections",
                    "https://arxiv.org/html/1234.23456",
                    "https://arxiv.org/pdf/1234.23456v1#page=3",
                    "https://arxiv.org/abs/1234.23456v1"):
            with self.subTest(ref=ref):
                prior["previous_refs"] = [ref]
                self.assertEqual(earlier_location(ref, self.inventory), ref)
                self.assertEqual([], correction_errors(self.entry, self.inventory, self.notes))
                self.assertTrue(correction_errors(dict(self.entry, passage_refs=[ref]), self.inventory, self.notes))
        self.assertEqual(earlier_location("sources/source_notes/ext_study.md:2-97", self.inventory), "2-97")
        self.assertEqual(earlier_location("sources/source_notes/ext_study.md", self.inventory), "whole note")
        for ref in ("https://arxiv.org/html/1234.23457", "https://arxiv.org/html/1234.23456#section",
                    "arXiv:1234.234567, Abstract", "arXiv:1234.23456, ", "arXiv:1234.23456, Table | 2",
                    "arXiv:1234.23456v0, Introduction", "https://arxiv.org/pdf/1234.23456v1#page=0",
                    "https://arxiv.org/pdf/1234.23457v1#page=2", "https://arxiv.org/pdf/1234.23456#page=1"):
            with self.subTest(ref=ref):
                prior["previous_refs"] = ["sources/source_notes/ext_study.md", ref]
                self.assertTrue(correction_errors(self.entry, self.inventory, self.notes))
        self.assertIsNone(earlier_location("arXiv:1234.23456, Abstract", dict(self.inventory, priority="author")))

    def test_wrong_work_edition_page_and_review_basis_fail(self):
        from validate_source_evidence_audit import correction_errors

        self.assertEqual([], correction_errors(self.entry, self.inventory, self.notes))
        for ref in ("https://arxiv.org/pdf/4321.23456v2#page=2",
                    "https://arxiv.org/pdf/1234.23456v3#page=2",
                    "https://arxiv.org/pdf/1234.23456v2#page=22",
                    "https://arxiv.org/abs/1234.23456v2",
                    "https://other.invalid/pdf/1234.23456v2#page=2",
                    "sources/source_notes/ext_study.md:1-2"):
            with self.subTest(ref=ref):
                self.assertTrue(correction_errors(dict(self.entry, passage_refs=[ref]), self.inventory, self.notes))
        for field, value in (("previous_refs", ["sources/source_notes/wrong.md:2-3"]),
                             ("previous_refs", []), ("previous_revision", "main"), ("checked_on", "today"),
                             ("finding", " "), ("basis", "author_note")):
            with self.subTest(field=field):
                change = dict(self.entry["passage_correction"], **{field: value})
                self.assertTrue(correction_errors(dict(self.entry, passage_correction=change), self.inventory, self.notes))

    def test_conference_abstract_and_full_paper_cannot_trade_locations(self):
        from validate_source_evidence_audit import correction_errors

        abstract = "https://example.org/paper-Abstract-Conference.html"
        paper = "https://example.org/paper-Paper-Conference.pdf"
        record = dict(self.inventory, arxiv_id=None, url=abstract, edition_url=paper)
        for basis, location, right, wrong in (
            ("abstract", "Conference abstract", abstract, paper + "#page=3"),
            ("paper", "PDF p. 3, Table 1", paper + "#page=3", abstract),
        ):
            self.entry["passage_correction"].update(basis=basis, location=location)
            for url in (right, wrong):
                issues = correction_errors(dict(self.entry, passage_refs=[url]), record, {})
                self.assertEqual(bool(issues), url == wrong)

    def test_correction_must_match_the_assigned_work_and_linked_edition(self):
        from validate_source_evidence_audit import correction_errors

        record = dict(id="ext_study", priority="external_literature",
                      url="https://example.org/catalog", edition_url="https://example.org/spec/PDF")
        revision = self.entry["passage_correction"]
        revision.update(previous_refs=["sources/source_notes/ext_study.md"],
                        location="PDF p. 7, section 4", basis="standard")
        self.entry["passage_refs"] = [record["edition_url"] + "#page=7"]
        self.assertEqual([], correction_errors(self.entry, record, self.notes))
        for link in (record["url"] + "#page=7", record["edition_url"] + "#page=17",
                     "https://other.org/spec/PDF#page=7", record["edition_url"]):
            with self.subTest(link=link):
                wrong = dict(self.entry, passage_refs=[link])
                self.assertTrue(correction_errors(wrong, record, self.notes))
        self.assertTrue(correction_errors(self.entry, dict(record, id="other"), self.notes))
        del record["edition_url"]
        self.entry["passage_refs"] = [record["url"]]
        revision.update(location="Overview", basis="publisher_summary")
        self.assertEqual([], correction_errors(self.entry, record, self.notes))
        self.entry["passage_refs"] = ["https://other.org/catalog"]
        self.assertTrue(correction_errors(self.entry, record, self.notes))

    def test_first_reading_checks_edition_without_inventing_a_previous_location(self):
        from validate_source_evidence_audit import correction_errors

        first = self.entry.pop("passage_correction")
        del first["previous_refs"], first["previous_revision"]
        self.entry["external_reading"] = first

        def errors(record=self.inventory, **changes):
            return correction_errors(dict(self.entry, **changes), record, self.notes)

        self.assertEqual([], errors())
        for changes in ({"passage_refs": []}, {"passage_review_state": "pending"},
                        {"passage_refs": ["https://arxiv.org/pdf/1234.23456v1#page=2"]},
                        {"passage_refs": ["https://arxiv.org/pdf/1234.23456v2#page=1"]},
                        {"external_reading": dict(first, previous_refs=[])},
                        {"external_reading": dict(first, checked_on="2999-01-01")},
                        {"passage_correction": first}, {"paper_review": {}},
                        {"external_reading": None}, {"passage_review_note": " "}):
            with self.subTest(changes=changes):
                self.assertTrue(errors(**changes))
        self.assertTrue(errors(dict(self.inventory, id="other")))
        self.assertTrue(errors(dict(self.inventory, priority="author")))

    def test_documentation_uses_the_registered_release(self):
        from validate_source_evidence_audit import correction_errors

        record = dict(id="ext_study", priority="external_literature", url="https://example.org/manual",
                      edition_url="https://example.org/v2/manual")
        del self.entry["passage_correction"]
        self.entry["external_reading"] = dict(basis="documentation", location="v2, Overview",
                                              finding="Describes the option.", checked_on="2026-12-11")
        self.entry["passage_refs"] = [record["edition_url"]]
        self.assertEqual([], correction_errors(self.entry, record, self.notes))
        for url in (record["url"], "https://example.org/v1/manual", "https://other.org/v2/manual"):
            self.assertTrue(correction_errors(dict(self.entry, passage_refs=[url]), record, self.notes))

    def test_publisher_page_and_pinned_manual_lines_must_agree_with_the_reading(self):
        from validate_source_evidence_audit import correction_errors

        del self.entry["passage_correction"]
        manual = "https://github.com/example/project/blob/" + "a" * 40 + "/README.md"
        for edition, location, fragment, wrong in (
            ("https://example.org/proceedings.pdf", "PDF p. 12, Figure 10", "#page=12",
             ["", "#page=1", "#page=012", "#page=120"]),
            (manual, "Release 2, lines 57-60", "#L57-L60",
             ["", "#L57", "#L57-L6", "#L57-L600", "#L60-L57", "#overview"]),
            (manual, "Release 2, line 57", "#L57", ["", "#L5", "#L57-L60"]),
        ):
            record = dict(id="ext_study", priority="external_literature", edition_url=edition)
            reading = dict(basis="paper" if edition.endswith(".pdf") else "documentation",
                           location=location, finding="Reports the setting.", checked_on="2026-12-12")
            with self.subTest(location=location):
                item = dict(self.entry, external_reading=reading, passage_refs=[edition + fragment])
                self.assertEqual([], correction_errors(item, record, self.notes))
                for suffix in wrong:
                    changed = dict(item, passage_refs=[edition + suffix])
                    self.assertTrue(correction_errors(changed, record, self.notes), suffix)
        reading["location"] = "Release 2, lines 60-57"
        item = dict(self.entry, external_reading=reading, passage_refs=[manual + "#L60-L57"])
        self.assertTrue(correction_errors(item, record, self.notes))

    def test_first_project_reading_binds_the_note_and_printed_lines(self):
        from hashlib import sha256
        from validate_source_evidence_audit import correction_errors

        base = "sources/source_notes/plan.md"
        record = {"id": "plan", "priority": "supporting"}
        notes = {"plan": "Method\n\nLimit\n", "other": "Method\n"}
        reading = dict(basis="author_note", checked_on="2026-12-11", location="Public note, lines 1, 3",
                       note_sha256=sha256(notes["plan"].encode()).hexdigest(), finding="A plan only.")
        entry = dict(source_id="plan", author_reading=reading, passage_refs=[base + ":1", base + ":3"],
                     passage_review_state="reviewed", passage_review_note="Compare the two costs.")
        self.assertEqual([], correction_errors(entry, record, notes))
        self.assertTrue(correction_errors(entry, record, dict(notes, plan="Change\n\nLimit\n")))
        for wrong in [dict(record, id="other"), dict(record, priority="external_literature"), {}]:
            self.assertTrue(correction_errors(entry, wrong, notes))
        for change in [{"previous_refs": []}, {"location": "Public note, lines 1–3"}, {"basis": "paper"},
                       {"finding": ""}, {"note_sha256": None}, {"checked_on": "tomorrow"}]:
            bad = dict(entry, author_reading=dict(reading, **change))
            self.assertTrue(correction_errors(bad, record, notes))
        for ref in [base, base + ":4", "sources/source_notes/other.md:1", "https://example.com/", "private.md:1"]:
            self.assertTrue(correction_errors(dict(entry, passage_refs=[ref, base + ":3"]), record, notes))
        for numbers in [(2, 3), (3, 1), (1, 1)]:
            bad = dict(entry, author_reading=dict(reading, location="Public note, lines %d, %d" % numbers),
                       passage_refs=[f"{base}:{n}" for n in numbers])
            self.assertTrue(correction_errors(bad, record, notes))
        for key in ("external_reading", "passage_correction", "paper_review"):
            self.assertTrue(correction_errors(dict(entry, **{key: {}}), record, notes))

    def test_author_notes_must_be_bounded_and_never_substitute_for_outside_evidence(self):
        from validate_source_evidence_audit import correction_errors

        self.entry["passage_correction"].update(basis="author_note", location="Evidence")
        self.entry["passage_refs"] = ["sources/source_notes/ext_study.md:1-2"]
        record = dict(self.inventory, priority="local_project", title="Design note")
        self.assertEqual([], correction_errors(self.entry, record, self.notes))
        self.assertTrue(correction_errors(self.entry, self.inventory, self.notes))
        for ref in ("sources/source_notes/ext_study.md:1-3", "sources/source_notes/ext_study.md",
                    "unpublished.md:1-2", "https://example.com/other"):
            self.assertTrue(correction_errors(dict(self.entry, passage_refs=[ref]), record, self.notes))

    def test_shared_passage_keeps_both_uses_and_changes_only_its_own_finding(self):
        import copy
        import json
        from book_knowledge_graph import Graph, INVENTORY, PAPER_LIBRARY, source_records

        primary = self.entry
        primary.update(mapped_support="A task", limits="One comparison")
        second = copy.deepcopy(primary)
        second["passage_review_note"] = "Repeat under a fixed budget."
        other = dict(primary, source_id="ext_other", passage_refs=["https://example.org/another"])
        del other["passage_correction"]
        books = {"a": [primary, other], "b": [second]}
        records = [dict(self.inventory, title="Study"), dict(self.inventory, id="ext_other", title="Other")]
        def compile_readings():
            chapters = {k: ({"id": k, "title": k, "file": f"chapters/{k}.qmd", "source_ids": [m["source_id"] for m in values],
                             "claim_source_mappings": values}, f"/{k}") for k, values in books.items()}
            bundle = {PAPER_LIBRARY: {"records": []}, INVENTORY: records}
            graph = Graph(lambda k: json.dumps(bundle[k]).encode())
            source_records(graph, chapters)
            readings = sync_scaffold.source_readings(records, {"parts": [{"id": "p", "title": "Part",
                                                         "chapters": [v[0] for v in chapters.values()]}]}, external=True)
            return readings, {(e["from"], e["to"]): e["qualifiers"] for e in graph.edges if e["predicate"] == "maps_source_passage"}

        text, before = compile_readings()
        self.assertEqual(1, text.count(primary["passage_correction"]["finding"]))
        self.assertIn(primary["passage_review_note"], text)
        self.assertIn(second["passage_review_note"], text)
        second["passage_correction"]["finding"] = "The order effect disappeared on the next task."
        revised, after = compile_readings()
        self.assertIn(primary["passage_correction"]["finding"], revised)
        self.assertIn(second["passage_correction"]["finding"], revised)
        self.assertEqual([("chapter:b", "source:ext_study")], [k for k in before if before[k] != after[k]])
        self.assertEqual("none", after[("chapter:b", "source:ext_study")]["evidence_effect"])
        self.assertNotIn("2-97", json.dumps(list(after.values())))


class ProjectionPreviewTests(unittest.TestCase):
    def test_scaffold_restores_prose_and_new_stub_if_configuration_fails(self):
        import build_tested_site_bundle as bundle

        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        stage = root / "build/.scaffold-incomplete"
        self.enterContext(patch.object(sync_scaffold, "ROOT", root))
        chapter = root / "chapters/new.qmd"
        prose = root / "README.md"
        config = root / "_quarto.yml"
        config.write_text("prior")
        prose.write_text("authored")

        def preview(rewrite):
            files = sync_scaffold.ScaffoldPreview()
            files.write(config, "next")
            if not files.exists(chapter):
                files.write(chapter, "new")
            if files.text(prose) == "authored":
                files.write(prose, "authored with count")
            return files, ()

        self.enterContext(patch.object(sync_scaffold, "preview", preview))
        files, _ = preview(False)
        exchange = bundle.exchange_directories

        def fail_config(src, dest):
            if dest == config:
                self.assertTrue(chapter.exists())
                self.assertEqual(prose.read_text(), "authored with count")
                raise OSError("config failed")
            exchange(src, dest)

        with patch.object(bundle, "exchange_directories", fail_config), self.assertRaisesRegex(OSError, "config failed"):
            sync_scaffold.install_scaffold(files, stage, False)
        self.assertEqual(prose.read_text(), "authored")
        self.assertEqual(config.read_text(), "prior")
        self.assertFalse(chapter.parent.exists())
        self.assertFalse(stage.exists())
        prose.write_text("new author edit")
        with self.assertRaisesRegex(ValueError, "changed during generation"):
            sync_scaffold.install_scaffold(files, stage, False)
        self.assertEqual(prose.read_text(), "new author edit")
        fresh, _ = preview(False)
        self.assertEqual(sync_scaffold.install_scaffold(fresh, stage, False), 2)
        self.assertEqual(chapter.read_text(), "new")
        self.assertEqual(prose.read_text(), "new author edit")
        self.assertEqual(sync_scaffold.install_scaffold(preview(False)[0], stage, False), 0)

    def test_paper_subsection_and_schema_require_distinct_public_targets(self):
        from hashlib import sha256
        from validate_source_evidence_audit import paper_review_errors

        def verify(raw, sections=("11.3", "A.8"), suffix="a.8-proof-object"):
            mapping = {"source_id": "work", "passage_review_state": "reviewed",
                       "paper_review": {"sections": list(sections), "checked_on": "2026-09-02",
                                        "paper_sha256": sha256(raw).hexdigest()},
                       "passage_refs": ["papers/work.qmd#proof-records", "papers/work.qmd#" + suffix]}
            return paper_review_errors(mapping, {"work": raw})

        paper = b"#### 11.3 Proof records\n### A.8 Proof object\n"
        self.assertEqual([], verify(paper))
        self.assertTrue(verify(paper, suffix="proof-object"))
        self.assertTrue(verify(paper, sections=("11.3", "A.80")))
        self.assertTrue(verify(paper + b"#### 11.3 Other version\n"))
        self.assertTrue(verify(paper.replace(b"A.8", b"B.8")))

    def test_paper_link_keeps_letters_together_across_an_apostrophe(self):
        from hashlib import sha256
        from validate_source_evidence_audit import paper_review_errors

        for word in ("model's", "model’s"):
            with self.subTest(word=word):
                raw = f"### 6.13 The {word} output\n".encode()
                entry = {"source_id": "work", "passage_review_state": "reviewed",
                         "passage_review_note": "Compare outputs before and after the change.",
                         "paper_review": {"sections": ["6.13"], "checked_on": "2026-09-02",
                                          "paper_sha256": sha256(raw).hexdigest()},
                         "passage_refs": ["papers/work.qmd#the-models-output"]}
                self.assertEqual([], paper_review_errors(entry, {"work": raw}))
                entry["passage_refs"] = ["papers/work.qmd#the-model-s-output"]
                self.assertTrue(paper_review_errors(entry, {"work": raw}))

    def test_distinct_rate_distortion_section_anchors(self):
        from hashlib import sha256
        from validate_source_evidence_audit import paper_review_errors

        raw = "### 4.5 Functional rate–distortion\n### 5.1 Functional rate-distortion\n".encode()
        refs = ["papers/work.qmd#functional-ratedistortion",
                "papers/work.qmd#functional-rate-distortion"]
        entry = {"source_id": "work", "passage_review_state": "reviewed",
                 "passage_review_note": "Compare the optimization domains.",
                 "paper_review": {"sections": ["4.5", "5.1"], "checked_on": "2026-09-02",
                                  "paper_sha256": sha256(raw).hexdigest()},
                 "passage_refs": refs}
        self.assertEqual([], paper_review_errors(entry, {"work": raw}))
        self.assertTrue(paper_review_errors(dict(entry, passage_refs=refs[::-1]), {"work": raw}))

    def test_numbered_sections_with_repeated_titles_require_the_correct_occurrence(self):
        from hashlib import sha256
        from validate_source_evidence_audit import paper_review_errors

        raw = (b"### 4.11 Effect Commit Kernel\n### 8.2 Qualification\n"
               b"### 11.4 Effect Commit Kernel\n#### 11.4.1 Effect Commit Kernel\n")
        link = "papers/work.qmd#effect-commit-kernel"
        refs = [link + "-1", link, link + "-2"]
        entry = {"source_id": "work", "passage_review_state": "reviewed",
                 "paper_review": {"sections": ["11.4", "4.11", "11.4.1"],
                                  "checked_on": "2026-09-02",
                                  "paper_sha256": sha256(raw).hexdigest()},
                 "passage_refs": refs}
        self.assertEqual([], paper_review_errors(entry, {"work": raw}))
        for wrong in ([link, link, link], refs[::-1], refs[:-1] + [link + "-3"]):
            self.assertTrue(paper_review_errors(dict(entry, passage_refs=wrong), {"work": raw}))

    def test_graph_keeps_appendix_sections_alongside_an_earlier_note(self):
        from book_knowledge_graph import paper_section_urls

        refs = ["papers/work.qmd#proof-records", "papers/work.qmd#a.8-proof-object",
                "papers/work.qmd#a.10-semantic-packet", "sources/source_notes/work.md"]
        entry = {"source_id": "work", "paper_review": {"sections": ["11.3", "A.8", "A.10"]},
                 "passage_refs": refs}
        self.assertEqual(paper_section_urls(entry), [
            "papers/work.html#proof-records", "papers/work.html#a.8-proof-object",
            "papers/work.html#a.10-semantic-packet"])
        for bad in [refs[:2], [refs[0], "papers/other.qmd#a.8-proof-object", refs[2]],
                    [refs[0], "papers/work.qmd#a..8-proof-object", refs[2]]]:
            with self.assertRaises(ValueError):
                paper_section_urls(dict(entry, passage_refs=bad))

    def test_prior_whole_paper_citation_cannot_replace_a_numbered_section(self):
        from book_knowledge_graph import paper_section_urls

        whole = "papers/work.qmd"
        location = whole + "#design"
        entry = {"source_id": "work", "paper_review": {"sections": ["4"]},
                 "passage_refs": [whole, location, "sources/source_notes/work.md"]}
        self.assertEqual(paper_section_urls(entry), ["papers/work.html#design"])
        for refs in ([whole], [location, "papers/other.qmd"], [location, whole + "#"]):
            with self.assertRaises(ValueError):
                paper_section_urls(dict(entry, passage_refs=refs))

    def test_archived_plain_text_needs_a_unique_search_phrase_in_its_public_range(self):
        from hashlib import sha256
        from validate_source_evidence_audit import paper_review_errors

        raw = (b"## Provenance\nCover statement\n## Original manuscript\n"
               b"Measured twice\nOne dataset only\nMeasured twice\nSecond result\n")
        ref = "papers/work.qmd#original-manuscript"
        one = {"find": "One dataset only", "lines": "4-5"}
        two = {"find": "Second result", "lines": "6-7"}
        review = dict(paper_sha256=sha256(raw).hexdigest(), checked_on="2026-12-11", passages=[one, two])

        def verify(changes, refs=None, text=raw):
            entry = dict(source_id="work", paper_review=dict(review, **changes), passage_review_state="reviewed",
                         passage_refs=[ref] if refs is None else refs)
            return paper_review_errors(entry, {"work": text})

        self.assertEqual([], verify({}))
        self.assertTrue(verify({}, text=raw + b"updated"))
        self.assertTrue(verify({"sections": ["4"]}))
        for bad in ([ref, ref], [ref + "-1"], [], [ref.replace("work", "other")]):
            self.assertTrue(verify({}, bad))
        for bad in (None, [], [two, one], [one, one], [one, dict(two, lines="5-7")],
                    [dict(one, lines="2-5", find="Cover statement")], [dict(one, lines="4-4")],
                    [dict(one, lines="5-30")], [dict(one, find="Measured twice")],
                    [dict(one, find="An unrelated phrase")], [dict(one, find=None)], [None]):
            self.assertTrue(verify({"passages": bad}))

    def test_numbered_paper_review_is_bound_to_public_bytes_and_sections(self):
        from hashlib import sha256
        from validate_source_evidence_audit import paper_review_errors

        raw = b"## 4. Design\n### 4.3 Capability envelope\n### 7.2 Verification layers\n"
        review = {"sections": ["4.3", "7.2"], "paper_sha256": sha256(raw).hexdigest(),
                  "checked_on": "2026-09-02"}
        refs = ["papers/work.qmd#capability-envelope", "papers/work.qmd#verification-layers",
                "sources/source_notes/work.md"]
        entry = {"source_id": "work", "paper_review": review, "passage_refs": refs,
                 "passage_review_state": "reviewed"}
        papers = {"work": raw}
        self.assertEqual([], paper_review_errors(entry, papers))
        self.assertTrue(paper_review_errors(entry, {}))
        self.assertTrue(paper_review_errors(entry, {"work": raw + b"Revision"}))
        for change in ({"sections": ["4", "7.2"]}, {"sections": ["4.3", "4.3"]},
                       {"sections": ["4.3", "8"]}, {"checked_on": "2099-02-31"}):
            self.assertTrue(paper_review_errors(dict(entry, paper_review={**review, **change}), papers))
        for changed in (refs[::-1], refs[:1], [refs[0].replace("work", "other"), refs[1]]):
            self.assertTrue(paper_review_errors(dict(entry, passage_refs=changed), papers))
        self.assertTrue(paper_review_errors(dict(entry, passage_review_state="reviewed_source_note"), papers))
        self.assertTrue(paper_review_errors(dict(entry, paper_review=None), papers))

    def test_source_intake_cannot_complete_an_individual_chapter_review(self):
        from sync_chapter_source_crosswalks import source_rows
        from sync_scaffold import chapter_source_index

        inventory = {"work": {"title": "Example", "source_crosswalk_review_state": "reviewed"}}
        chapter = {"id": "example", "file": "chapters/example.qmd", "title": "Example",
                   "source_ids": ["work"], "claim_source_mappings": []}
        structure = {"parts": [{"chapters": [chapter]}]}
        intake_only = source_rows(["work"], inventory, chapter)
        self.assertIn("Reviewed at source intake", intake_only)
        self.assertIn("No claim mapping", intake_only)
        self.assertNotIn("Passage-reviewed", intake_only)
        before = chapter_source_index(structure)
        self.assertIn("1 assigned · 0 mapped · 0 with a recorded passage review", before)
        mapping = {"source_id": "work", "passage_review_state": "accepted", "passage_refs": [" "]}
        chapter["claim_source_mappings"].append(mapping)
        self.assertIn("Passage review open", source_rows(["work"], inventory, chapter))
        self.assertIn("Mapped, passage review open (1)", chapter_source_index(structure))
        mapping["passage_refs"] = ["sources/source_notes/work.md:1"]
        note_row = source_rows(["work"], inventory, chapter)
        self.assertIn("Source note only", note_row)
        self.assertNotIn("External comparator", note_row)
        self.assertIn("Reviews that cite only local notes — 1.", chapter_source_index(structure))
        mapping["passage_refs"].append("Example paper, p. 2")
        inventory["work"].update(title="Does it work?", priority="external_literature")
        mapping["limits"] = "Only this population."
        table = source_rows(["work"], inventory, chapter)
        self.assertIn("External comparator", table)
        self.assertNotIn("Source note only", table)
        self.assertIn("Only this population.", table)
        self.assertNotIn("Does it work?.", table)
        self.assertIn("#what-the-stack-thesis-commits-us-to", table)
        self.assertIn("Reviews that cite only local notes — 0.", chapter_source_index(structure))
        chapter["claim_source_mappings"].clear()
        self.assertEqual(before, chapter_source_index(structure))

    def test_shared_source_queue_tracks_each_use_and_restores_after_reassignment(self):
        from validate_source_evidence_audit import open_assignments

        inventory = {"paper": {"priority": "external_literature"}, "memo": {}}
        reviewed = {"source_id": "paper", "passage_review_state": "accepted",
                    "passage_refs": ["sources/source_notes/paper.md:2"]}
        pending = dict(reviewed, passage_refs=[])
        chapters = [
            {"id": "first", "file": "first.qmd", "source_ids": ["paper"],
             "claim_source_mappings": [reviewed]},
            {"id": "second", "file": "second.qmd", "source_ids": ["paper"],
             "claim_source_mappings": [pending]},
            {"id": "third", "file": "third.qmd", "source_ids": ["memo"]},
        ]
        original = open_assignments(chapters, inventory)
        self.assertIn("2 open assignments across 2 sources", original)
        self.assertIn("| External | 0 | 1 |", original)
        self.assertIn("| Author and project | 1 | 0 |", original)
        chapters[2]["source_ids"].append("paper")
        changed = open_assignments(chapters, inventory)
        self.assertIn("3 open assignments across 2 sources", changed)
        self.assertIn("| External | 1 | 1 |", changed)
        self.assertEqual(1, changed.count("source_notes/paper.md"))
        self.assertIn("| 2 | [`third`](../third.qmd) | [`second`](../second.qmd) |", changed)
        self.assertNotIn("first.qmd", changed)
        chapters[2]["source_ids"].pop()
        self.assertEqual(original, open_assignments(chapters, inventory))

    def test_reviewed_note_queue_keeps_shared_and_original_accounts_separate(self):
        from validate_source_evidence_audit import note_only_reviews, open_assignments

        inventory = {"paper": {"priority": "external_literature"}, "memo": {}}
        chapters = [{"id": name, "file": name + ".qmd", "source_ids": ["paper"],
                     "claim_source_mappings": [{"source_id": "paper", "passage_review_state": "reviewed",
                                                "passage_refs": ["sources/source_notes/paper.md:2"]}]}
                    for name in ("first", "second")]
        self.assertIn("#reviews-that-cite-only-local-notes", open_assignments(chapters, inventory))
        chapters[1]["source_ids"].append("memo")
        self.assertIn("1 open assignment across 1 source", open_assignments(chapters, inventory))
        pairs = {("first", "paper"), ("second", "paper"), ("second", "memo")}
        report = note_only_reviews(chapters, inventory, pairs)
        external, project = report.split("### Author and project work")
        self.assertIn("| 2 | [`first`](../first.qmd) · [`second`](../second.qmd)", external)
        self.assertNotIn("memo.md", external)
        self.assertIn("memo.md) | 1 | [`second`]", project)
        self.assertNotIn("first.qmd", project)
        pairs.remove(("first", "paper"))
        self.assertNotIn("first.qmd", note_only_reviews(chapters, inventory, pairs))
        self.assertNotIn("|", note_only_reviews(chapters, inventory, set()))

    def test_passage_labels_do_not_turn_missing_references_into_reviews(self):
        import validate_source_evidence_audit as audit

        for refs in ([], [" "], [None], {}, True, "  ", ["one", ""]):
            self.assertFalse(audit.passage_reviewed({"passage_review_state": "reviewed", "passage_refs": refs}))
        for refs in ("one", ["one", "two"]):
            self.assertTrue(audit.passage_reviewed({"passage_review_state": "accepted", "passage_refs": refs}))
            self.assertFalse(audit.passage_reviewed({"passage_review_state": "reviewed_source_note", "passage_refs": refs}))

    def test_note_locations_are_one_based_inclusive_and_counted_separately(self):
        from validate_source_evidence_audit import note_references

        note = "sources/source_notes/example.md"
        notes = {"example": "first\nsecond\nthird\n"}
        refs = [note, note + ":1-3", note + ":3", note + ":0", note + ":3-2", note + ":1-4"]
        only, counts, invalid = note_references({"passage_refs": refs}, notes)
        self.assertTrue(only)
        self.assertEqual({"notes": 6, "whole": 1, "in_bounds": 2, "invalid": 3}, counts)
        self.assertEqual(3, len(invalid))
        only, counts, _ = note_references({"passage_refs": [note, "a published page", "sources/source_notes/../other.md"]}, notes)
        self.assertFalse(only)
        self.assertEqual(1, counts["notes"])
        self.assertEqual(1, note_references({"passage_refs": [note]}, {})[1]["invalid"])

    def test_promoted_fixture_requires_complete_and_resolvable_mappings(self):
        import validate_source_evidence_audit as audit

        chapter = {"id": "sample", "title": "Example", "file": "sample.qmd", "source_ids": ["note"],
                   "evidence_level": "source-derived", "claim_source_mappings": []}
        structure = {"parts": [{"chapters": [chapter]}]}
        with patch.object(audit, "read_json", side_effect=lambda path: structure if path == audit.STRUCTURE else [{"id": "note"}]), \
             patch.object(audit, "note_texts", return_value={"note": "sample"}), \
             patch.object(audit, "appendix_c_has_current_counts", return_value=True):
            self.assertTrue(audit.build_report()[1])
            mapping = {"source_id": "note", "mapped_support": "comparison", "limits": "one sample",
                       "passage_review_state": "reviewed", "passage_refs": ["sources/source_notes/note.md:2"]}
            chapter["claim_source_mappings"].append(mapping)
            self.assertTrue(audit.build_report()[1])
            mapping["passage_refs"] = ["published version, p. 2"]
            self.assertEqual([], audit.build_report()[1])
            chapter["source_ids"].append("note")
            self.assertTrue(audit.build_report()[1])

    def test_failed_source_edit_preserves_prior_report_and_recovery_is_repeatable(self):
        import validate_source_evidence_audit as audit

        key = "ext_pluralistic_moral_gap_2026"
        chapter = "moral-uncertainty-and-value-conflict"
        notes = audit.note_texts()
        self.assertIn(chapter, notes[key])
        invalid = dict(notes, **{key: notes[key].replace(chapter, "unassigned")})
        expected = audit.REPORT.read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory).resolve() / "report.md"
            import shutil
            root = path.parent
            (root / "papers").mkdir()
            for public in [audit.ROOT / "papers/paper_library.json", *(audit.ROOT / "papers").glob("*.qmd")]:
                shutil.copyfile(public, root / "papers" / public.name)
            with patch.multiple(audit, ROOT=root, REPORT=path), patch.object(sys, "argv", ["audit", "--write"]), \
                 contextlib.redirect_stdout(io.StringIO()) as log:
                audit.main()
                stamp = path.stat().st_mtime_ns
                self.assertEqual(expected, path.read_bytes())
                with patch.object(audit, "note_texts", return_value=invalid), self.assertRaises(SystemExit) as failure:
                    audit.main()
                self.assertEqual(1, failure.exception.code)
                self.assertIn(key, log.getvalue())
                self.assertIn(chapter, log.getvalue())
                self.assertEqual((expected, stamp), (path.read_bytes(), path.stat().st_mtime_ns))
                audit.main()
                self.assertEqual((expected, stamp), (path.read_bytes(), path.stat().st_mtime_ns))

    def test_invalid_human_view_cannot_replace_ledger_or_status_row(self):
        import argparse
        import validate_live_human_view_status_ledger as ledger

        metrics, errors = ledger.collect_metrics()
        self.assertFalse(errors)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            status = root / "status.md"
            status.write_text("| Live Human view | earlier |\n")
            with patch.multiple(ledger, ROOT=root, LEDGER=root / "ledger.md", STATUS=status), \
                 patch.object(ledger, "collect_metrics", return_value=(metrics, ["invalid overlay"])):
                result = ledger.validate(argparse.Namespace(write=True, write_status_row=True))
            self.assertEqual(["invalid overlay"], result)
            self.assertEqual("| Live Human view | earlier |\n", status.read_text())
            self.assertFalse((root / "ledger.md").exists())

    def test_human_view_refuses_ambiguous_rows_and_recovers_both_files(self):
        import argparse
        import build_tested_site_bundle as bundle
        import validate_live_human_view_status_ledger as ledger

        args = argparse.Namespace(write=True, write_status_row=True)
        metrics, errors = ledger.collect_metrics()
        self.assertFalse(errors)
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        status, report = root / "status.md", root / "ledger.md"
        self.enterContext(patch.multiple(ledger, ROOT=root, LEDGER=report, STATUS=status))
        self.enterContext(patch.object(ledger, "collect_metrics", return_value=(metrics, [])))
        report.write_text("old")
        status.write_text("| Live Human view | A |\n| Live Human view | B |\n")
        with self.assertRaisesRegex(ValueError, "exactly one"):
            ledger.validate(args)
        self.assertEqual(report.read_text(), "old")
        original = b"intro\r\n| Live Human view | A |\r\nkeep this ending"
        status.write_bytes(original)
        exchange = bundle.exchange_directories

        def interrupt(src, dest):
            if dest == status:
                self.assertNotEqual(report.read_text(), "old")
                raise KeyboardInterrupt
            exchange(src, dest)

        with patch.object(bundle, "exchange_directories", interrupt), self.assertRaises(KeyboardInterrupt):
            ledger.validate(args)
        self.assertEqual(status.read_bytes(), original)
        self.assertEqual(report.read_text(), "old")
        self.assertFalse((root / "build/.human-view-ledger-incomplete").exists())
        self.assertEqual(ledger.validate(args), [])
        self.assertEqual(status.read_bytes(), original.replace(b"| Live Human view | A |",
                                                              ledger.compact_status_row(metrics).encode()))
        with patch.object(bundle, "exchange_directories", side_effect=AssertionError):
            self.assertEqual(ledger.validate(args), [])

    def test_bad_orientation_cannot_write_pending_snapshot(self):
        import validate_v1_status_snapshot as snapshot

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory).resolve() / "snapshot.md"
            original = snapshot.STATUS.read_text()
            path.write_text(original)
            # Read the real book metrics, but lease only the disposable destination.
            refresh = snapshot.refresh

            def isolated_refresh(_root, *args, **kwargs):
                return refresh(path.parent, *args, **kwargs)

            with patch.object(snapshot, "STATUS", path), patch.object(sys, "argv", ["snapshot", "--write"]), \
                 patch.object(snapshot, "refresh", isolated_refresh), \
                 patch.object(snapshot, "human_bridge_metrics", return_value=(1, 1, 1, 0)), \
                 patch.object(snapshot, "sync_dynamic_table_rows", return_value=original + "staged change\n"), \
                 contextlib.redirect_stdout(io.StringIO()) as output, self.assertRaises(SystemExit):
                snapshot.main()
            self.assertIn("Orientation minimum", output.getvalue())
            self.assertEqual(original, path.read_text())

    def test_claim_writer_preserves_prior_file_on_interruption_and_skips_unchanged_outputs(self):
        import build_claim_atom_registry as builder
        import build_tested_site_bundle as bundle

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            registry, queue, report, dossiers = (root / name for name in ("atoms.json", "queue.json", "review.md", "dossiers"))
            built = ({"summary": {"atom_count": 0}}, {"summary": {"candidate_count": 1}}, "Summary", {"one": "First"})
            with patch.multiple(builder, ROOT=root, REGISTRY=registry, QUEUE=queue, REPORT=report, DOSSIERS=dossiers), \
                 patch.object(builder, "build", return_value=built) as generate, \
                 patch.object(sys, "argv", ["build_claim_atom_registry.py"]), contextlib.redirect_stdout(io.StringIO()):
                builder.main()
                prior = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file()}
                changed_queue = {"summary": {"candidate_count": 2}}
                generate.return_value = ({"summary": {"atom_count": 2}}, changed_queue, "New", {"one": "Updated"})
                exchange = bundle.exchange_directories

                def stop_last(src, dest):
                    if dest == registry:
                        self.assertEqual(report.read_text(), "New")
                        self.assertEqual(queue.read_text(), builder.dump(changed_queue))
                        raise OSError("interrupted")
                    exchange(src, dest)

                with patch.object(bundle, "exchange_directories", stop_last):
                    with self.assertRaises(OSError):
                        builder.main()
                self.assertEqual(prior, {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in root.rglob("*") if p.is_file()})
                self.assertFalse((root / "build/.claim-census-incomplete").exists())
                generate.return_value = (built[0], changed_queue, *built[2:])
                with patch.object(builder, "build", side_effect=[generate.return_value, built]), \
                     self.assertRaisesRegex(ValueError, "sources or prior outputs changed"):
                    builder.main()
                with patch.object(sys, "argv", ["build_claim_atom_registry.py", "--check"]):
                    with self.assertRaisesRegex(SystemExit, "queue.json"):
                        builder.main()
                builder.main()
                self.assertEqual(queue.read_text(), builder.dump(generate.return_value[1]))
                for path in prior.keys() - {queue}:
                    self.assertEqual(prior[path], (path.read_bytes(), path.stat().st_mtime_ns))
                with patch.object(bundle, "exchange_directories", side_effect=AssertionError("unchanged write")):
                    builder.main()

    def test_preview_exposes_updates_and_additions_without_touching_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            original = root / "existing.txt"
            original.write_text("old")
            stamp = original.stat().st_mtime_ns
            files = ProjectionFiles(write=False)
            files.write(original, "new")
            files.write(root / "missing/nested.txt", "added")
            self.assertEqual("new", files.text(original))
            self.assertTrue(files.exists(root / "missing/nested.txt"))
            self.assertEqual("old", original.read_text())
            self.assertEqual(stamp, original.stat().st_mtime_ns)
            self.assertFalse((root / "missing").exists())
            self.assertEqual(["update", "add"], [row["operation"] for row in files.changes(root)])

    def test_unchanged_write_preserves_timestamp_and_mode(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory).resolve() / "owner.txt"
            path.write_text("same")
            path.chmod(0o640)
            stamp = path.stat().st_mtime_ns
            files = ProjectionFiles()
            files.write(path, "same")
            self.assertEqual(stamp, path.stat().st_mtime_ns)
            files.write(path, "changed")
            self.assertEqual(0o640, path.stat().st_mode & 0o777)
            self.assertEqual("changed", path.read_text())

    def test_replacement_failure_preserves_owner_and_cleans_stage(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            path = root / "owner.txt"
            path.write_text("old")
            with patch("projection_files.os.replace", side_effect=OSError("interrupted")):
                with self.assertRaises(OSError):
                    ProjectionFiles().write(path, "replacement")
            self.assertEqual("old", path.read_text())
            self.assertEqual([path], list(root.iterdir()))

    def test_symlink_target_cannot_be_rewritten(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            path = root / "owner"
            path.write_text("old")
            alias = root / "alias"
            alias.symlink_to(path)
            with self.assertRaises(ValueError):
                ProjectionFiles().write(alias, "changed")
            self.assertEqual("old", path.read_text())

    def test_quarto_preview_reports_drift_without_creating_configuration(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            files = ProjectionFiles(write=False)
            with patch.object(sync_scaffold, "ROOT", root):
                sync_scaffold.write_quarto({"parts": [], "appendices": []}, files=files)
            rows = files.changes(root)
            by_path = {row["path"]: row for row in rows}
            self.assertEqual("add", by_path["_quarto.yml"]["operation"])
            self.assertEqual("add", by_path["assets/search-navigation.html"]["operation"])
            self.assertFalse((root / "_quarto.yml").exists())
            self.assertFalse((root / "assets/search-navigation.html").exists())



class ManifestReplacementTests(unittest.TestCase):
    def setUp(self):
        import projection_files as owner
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name).resolve()
        self.path = self.folder / "manifest.json"
        self.path.write_text('{"version": 1}\n')
        self.before = self.path.read_bytes()
        self.owner = owner
        self.value = {"version": 2}

    def install(self, refresh):
        with contextlib.redirect_stderr(io.StringIO()) as notice:
            self.owner.install_manifest(self.path, self.before, self.value, refresh)
        self.assertIn(f"Replacing {self.path}", notice.getvalue())

    def test_output_change_before_or_during_build_is_preserved(self):
        def edit():
            self.path.write_text("user edit")
            return self.value

        with self.assertRaisesRegex(ValueError, "before installation"):
            self.install(edit)
        with self.assertRaisesRegex(ValueError, "during generation"):
            self.install(lambda: self.value)
        self.assertEqual("user edit", self.path.read_text())
        self.assertEqual([self.path], list(self.folder.iterdir()))

    def test_stale_generation_and_corrupted_stage_leave_previous_bytes(self):
        def corrupt():
            staged, = self.folder.glob("*.incomplete")
            staged.write_text("{}")
            return self.value

        for refresh, reason in [(lambda: {}, "inputs changed"), (corrupt, "staged manifest changed")]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                self.install(refresh)
            self.assertEqual(self.before, self.path.read_bytes())
            self.assertEqual([self.path], list(self.folder.iterdir()))

    def test_failed_flush_or_exchange_keeps_previous_manifest(self):
        for method in ("fsync", "replace"):
            with self.subTest(method=method), patch.object(self.owner.os, method, side_effect=OSError("failure")):
                with self.assertRaisesRegex(OSError, "failure"):
                    self.install(lambda: self.value)
            self.assertEqual(self.before, self.path.read_bytes())
            self.assertEqual([self.path], list(self.folder.iterdir()))

    def test_abrupt_exit_retains_identifiable_stage_outside_owner_path(self):
        import subprocess
        program = """
from pathlib import Path
import os
import sys
from projection_files import install_manifest
p = Path(sys.argv[1])
install_manifest(p, p.read_bytes(), {"version": 2}, lambda: os._exit(23))
"""
        job = subprocess.run([sys.executable, "-B", "-c", program, str(self.path)],
                             cwd=Path(self.owner.__file__).parent, capture_output=True, timeout=15)
        self.assertEqual(23, job.returncode, job.stderr)
        self.assertEqual(self.before, self.path.read_bytes())
        staged, = self.folder.glob(".manifest.json.*.incomplete")
        self.assertEqual(self.value, json.loads(staged.read_bytes()))
        self.install(lambda: self.value)
        self.assertTrue(staged.is_file())
        self.assertEqual(self.value, json.loads(self.path.read_bytes()))

    def test_staged_check_ignores_elapsed_time_but_keeps_revision(self):
        self.value.update(clock="earlier", revision="one")
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaisesRegex(ValueError, "inputs changed"):
                self.owner.install_manifest(self.path, self.before, self.value,
                                            lambda: dict(self.value, revision="two"), clock_field="clock")
            self.assertEqual(self.before, self.path.read_bytes())
            self.owner.install_manifest(self.path, self.before, self.value,
                                        lambda: dict(self.value, clock="later"), clock_field="clock")
        current = self.path.read_bytes()
        self.assertEqual(self.value, json.loads(current))
        with patch.object(self.owner.os, "replace", side_effect=AssertionError("unchanged rewrite")):
            self.owner.install_manifest(self.path, current, self.value, lambda: self.value)

    def test_proof_plan_places_generation_before_each_direct_consumer(self):
        from validation_projection_plan import plan
        root = Path(__file__).resolve().parents[1]
        registry = json.loads((root / "validation/registry.json").read_bytes())
        consumers = [r["id"] for r in registry["current_projections"]
                     if "proofs/proof_manifest.json" in r["inputs"]]
        self.assertIn("proof-depth", consumers)
        for path in ("docs/book_outline.md", "lean/AsiStackProofs/New.lean", "scripts/sync_proof_manifest.py"):
            result = plan(registry, [path], root)
            owners = [r["id"] for r in result["projections"]]
            position = owners.index("proof-manifest")
            self.assertTrue(all(owners.index(k) > position for k in consumers))
            self.assertIn("sync_proof_manifest.py", [r["script"] for r in result["checks"]])


class SourceRefreshTests(unittest.TestCase):
    def setUp(self):
        import sync_chapter_source_crosswalks as cross
        import sync_outline_source_queues as outline

        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.root = root
        self.cross, self.outline = cross, outline
        structure = root / "book_structure.json"
        self.enterContext(patch.multiple(cross, ROOT=root, STRUCTURE=structure, INVENTORY=root / "inventory.json",
                                         PAPER_LIBRARY=root / "library.json"))
        self.enterContext(patch.multiple(outline, ROOT=root, STRUCTURE=structure, OUTLINE=root / "outline.md"))
        self.one, self.two = (root / "chapters" / f"{name}.qmd" for name in ("one", "two"))
        self.one.parent.mkdir()
        self.chapters = [{"file": f"chapters/{name}.qmd", "id": name, "source_ids": ["paper"]}
                         for name in ("one", "two")]
        structure.write_text(json.dumps({"parts": [{"chapters": self.chapters}]}))
        cross.INVENTORY.write_text(json.dumps([{"id": "paper", "title": "Example"}]))
        for path in (self.one, self.two):
            path.write_bytes(b"Authored\r\n\r\n## Source crosswalk\r\n\r\nProse\r\n\r\n## Next\r\nKeep")
        outline.OUTLINE.write_bytes(b"### One\r\nStable ID: `one`\r\nSource loading queue:\r\n"
                                    b"| Primary | handwritten |\r\nDraft arc:\r\nProse")
        self.stage = root / "build/.scaffold-incomplete"

    def test_late_interruption_restores_chapters_and_clean_run_skips_writes(self):
        import build_tested_site_bundle as bundle

        run = self.cross.synchronize_chapter_source_crosswalks
        before = {p: (p.read_bytes(), p.stat().st_ino) for p in (self.one, self.two)}
        self.assertEqual(run(False), 2)
        exchange = bundle.exchange_directories

        def interrupt(src, dest):
            if dest == self.two:
                self.assertIn("reconciliation:end", self.one.read_text())
                raise KeyboardInterrupt
            exchange(src, dest)

        with patch.object(bundle, "exchange_directories", interrupt), self.assertRaises(KeyboardInterrupt):
            run(True)
        self.assertEqual(before, {p: (p.read_bytes(), p.stat().st_ino) for p in before})
        self.assertFalse(self.stage.exists())
        with patch.object(self.cross, "paper_records", wraps=self.cross.paper_records) as papers:
            self.assertEqual(run(True), 2)
            self.assertEqual(papers.call_count, 3)  # Once per pass, independent of the number of chapters.
        with patch.object(bundle, "exchange_directories", side_effect=AssertionError):
            self.assertEqual(run(True), 0)
        for path in before:
            self.assertTrue(path.read_bytes().endswith(b"## Next\r\nKeep"))
            self.assertNotIn(b"\n", path.read_bytes().replace(b"\r\n", b""))

    def test_malformed_or_edited_crosswalk_stops_before_earlier_change(self):
        run = self.cross.synchronize_chapter_source_crosswalks
        original = self.one.read_bytes()
        generated = self.cross.source_rows(["paper"], {"paper": {}}, {})
        for broken in (generated + generated, generated.replace(":end", ":broken"),
                       generated.replace("<!-- manifest", "Keep this author note\n<!-- manifest")):
            self.two.write_text("## Source crosswalk\n" + broken)
            with self.assertRaises(ValueError):
                run(True)
            self.assertEqual(self.one.read_bytes(), original)
            self.assertIn(broken, self.two.read_text())
            self.assertFalse(self.stage.exists())

    def test_outline_round_trip_and_unexpected_row_content(self):
        run = self.outline.synchronize_outline_source_queues
        outline = self.outline.OUTLINE
        original = outline.read_bytes()
        self.assertEqual(run(False), 1)
        self.assertEqual(outline.read_bytes(), original)
        self.assertEqual(run(True), 1)
        updated = outline.read_bytes()
        self.assertIn(b"handwritten |\r\n| Manifest assignment", updated)
        self.assertTrue(updated.endswith(b"Draft arc:\r\nProse"))
        self.assertEqual(run(True), 0)
        for changed in (updated.replace(b"Generated", b"Author note. Generated"),
                        updated.replace(b"Draft arc:", b"| Manifest assignment reconciliation | x |\r\nDraft arc:")):
            outline.write_bytes(changed)
            with self.assertRaises(ValueError):
                run(True)
            self.assertEqual(outline.read_bytes(), changed)
        outline.write_bytes(updated)
        self.chapters[0]["source_ids"] = []
        self.cross.STRUCTURE.write_text(json.dumps({"parts": [{"chapters": self.chapters}]}))
        self.assertEqual(run(True), 1)
        self.assertEqual(outline.read_bytes(), original)

    def test_retained_scaffold_stage_blocks_both_writers_and_shared_status(self):
        import source_refresh

        self.stage.mkdir(parents=True)
        for write in (False, True):
            for command in (self.outline.synchronize_outline_source_queues,
                            self.cross.synchronize_chapter_source_crosswalks):
                with self.assertRaisesRegex(ValueError, "interrupted"):
                    command(write)
            with self.assertRaisesRegex(ValueError, "interrupted"):
                source_refresh.refresh(self.root, source_refresh.STATUS_GROUPS, self.fail, write=write)
        self.assertTrue(self.stage.exists())

    def test_status_preserves_other_cells_and_rejects_malformed_rows(self):
        from validate_v1_status_snapshot import sync_dynamic_table_rows

        row = "| Book structure | new |"
        old = "| Book structure | 2 | reviewer |"
        self.assertEqual(sync_dynamic_table_rows(old, [row]), "| Book structure | new | reviewer |")
        for bad in (old + "\n" + old, "| Book structure | broken\n| Author | keep |"):
            with self.assertRaisesRegex(ValueError, "expected one"):
                sync_dynamic_table_rows(bad, [row])

    def test_status_writers_reject_invalid_metrics_and_late_source_drift(self):
        import validate_non_infrastructure_measured_slice_status_ledger as measured
        import validate_release_surface_status_ledger as release
        import validate_project_theseus_static_import_status_ledger as theseus
        import validate_live_human_view_status_ledger as human

        for mod in (measured, release, theseus, human):
            with self.subTest(mod=mod.__name__), contextlib.ExitStack() as patches:
                ledger = self.root / "ledger.md"
                status = self.root / "status.md"
                ledger.write_text("prior")
                status.write_text("| Test | old |")
                patches.enter_context(patch.multiple(mod, ROOT=self.root, LEDGER=ledger, STATUS=status))
                collect = patches.enter_context(patch.object(mod, "collect_metrics"))
                patches.enter_context(patch.object(mod, "compact_status_row", return_value="| Test | new |"))
                patches.enter_context(patch.object(mod, "build_report", return_value="updated"))
                patches.enter_context(patch.object(sys, "argv", [mod.__file__, "--write", "--write-status-row"]))
                collect.side_effect = [({"count": 1}, ["source failed"]),
                                       ({"count": 1}, []), ({"count": 1}, []), ({"count": 2}, ["late error"])]
                for error in ("source failed", "late error"):
                    with contextlib.redirect_stdout(io.StringIO()) as log, self.assertRaises(SystemExit):
                        mod.main()
                    self.assertIn(error, log.getvalue())
                    self.assertEqual(ledger.read_text(), "prior")
                    self.assertEqual(status.read_text(), "| Test | old |")
                    self.assertFalse((self.root / "build/.status-incomplete").exists())

    def test_public_counts_reject_duplicates_and_authored_insertions(self):
        import sync_public_trust_metrics as trust

        page = trust.ROOT / "README.md"
        with self.assertRaisesRegex(ValueError, "expected one"):
            trust.replace_once("12 records, 10 records", r"\d+ records", "13 records", page)
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            trust.replace_optional("12 records, 10 records", r"\d+ records", "13 records")
        block = "<!-- start -->\nCounts 12 and 34\n<!-- end -->"
        prior = "Author\n" + block.replace("12", "11") + "\nKeep"
        self.assertEqual(trust.update_status_block(prior, block, page), "Author\n" + block + "\nKeep")
        for malformed in (prior + block, prior.replace("Counts", "Authored\nCounts")):
            with self.assertRaises(ValueError):
                trust.update_status_block(malformed, block, page)


if __name__ == "__main__":
    unittest.main()
