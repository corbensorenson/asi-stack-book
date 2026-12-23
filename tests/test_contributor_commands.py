"""Check the scope of contributor commands and the public counts they produce."""

from collections import Counter
import contextlib
import gzip
import hashlib
import importlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import book


class RetiredChapterTests(unittest.TestCase):
    def setUp(self):
        import finalize_public_reading_routes as routes
        from sync_scaffold import HISTORICAL_CHAPTER_STUBS
        self.routes = routes
        tmp = tempfile.TemporaryDirectory(prefix="retired-chapter-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.site = self.root / "site"
        self.names = set(HISTORICAL_CHAPTER_STUBS)
        self.assertEqual(self.names, {f"chapters/{key}.html" for key in routes.RETIRED_CHAPTER_STUBS})
        self.chapters = [row for part in json.loads((book.ROOT / "book_structure.json").read_bytes())["parts"]
                         for row in part["chapters"]]
        for directory in (self.root, self.site):
            (directory / "chapters").mkdir(parents=True)
        for name in self.names:
            (self.root / name).write_bytes((book.ROOT / name).read_bytes())
        for target in routes.RETIRED_CHAPTER_STUBS.values():
            (self.site / "chapters" / (target + ".html")).write_text("active")
        self.example = sorted(self.names)[0]

    def project(self, write=False):
        outputs = self.routes.ProjectionFiles(write=write)
        with patch.object(self.routes, "ROOT", self.root):
            self.routes.project_retired_chapters(self.site, self.chapters, self.names, outputs)
        return outputs.changes(self.site)

    def test_only_declared_redirects_and_digest_inputs(self):
        inputs = book.html_inputs(book.ROOT, [])
        for name in self.names | {"scripts/validate_chapter_consolidation_sequence.py"}:
            self.assertEqual(inputs[name], hashlib.sha256((book.ROOT / name).read_bytes()).hexdigest())
        extra = "chapters/stray.html"
        (self.root / extra).write_text("unrelated")
        self.assertEqual({row["path"] for row in self.project()}, self.names)
        self.assertFalse((self.site / self.example).exists())
        self.assertEqual(self.project(True), [])
        self.assertFalse((self.site / extra).exists())
        for name in self.names:
            self.assertEqual((self.site / name).read_bytes(), (self.root / name).read_bytes())

    def test_missing_and_changed_output_are_reported_without_repair(self):
        self.project(True)
        page = self.site / self.example
        page.write_text("wrong page")
        self.assertEqual(self.project()[0]["operation"], "update")
        self.assertEqual(page.read_text(), "wrong page")
        page.unlink()
        self.assertEqual(self.project()[0]["operation"], "add")
        self.assertFalse(page.exists())

    def test_refuse_unknown_or_reactivated_source(self):
        self.names.remove(self.example)
        with self.assertRaisesRegex(ValueError, "tracked redirect"):
            self.project(True)
        self.names.add(self.example)
        self.chapters.append({"file": self.example.replace(".html", ".qmd")})
        with self.assertRaisesRegex(ValueError, "invalid retirement"):
            self.project(True)
        self.assertFalse((self.site / self.example).exists())

    def test_wrong_destination_or_missing_fallback(self):
        page = self.root / self.example
        original = page.read_text()
        for before, after in [('url=', 'url=elsewhere-'), ('rel="canonical"', 'rel="other"'),
                              ('<a href=', '<a data-href='), ('<head>', '<head><meta http-equiv="refresh">')]:
            with self.subTest(change=before):
                self.assertIn(before, original)
                page.write_text(original.replace(before, after))
                with self.assertRaisesRegex(ValueError, "recorded destination"):
                    self.project(True)
                self.assertFalse((self.site / self.example).exists())

    def test_target_must_exist_and_redirect_must_be_ordinary(self):
        target = self.routes.RETIRED_CHAPTER_STUBS[Path(self.example).stem]
        page = self.site / "chapters" / (target + ".html")
        page.unlink()
        with self.assertRaisesRegex(ValueError, "unavailable current chapter"):
            self.project(True)
        page.write_text("restored")
        old = self.root / self.example
        old.unlink()
        old.symlink_to(page)
        with self.assertRaisesRegex(ValueError, "ordinary tracked redirect"):
            self.project(True)


class GraphReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.compare = book.book_semantic_diff.compare_graphs

    def snapshot(self, name, *, change=None, mtime=0, bad_digest=False):
        compiler = book.book_semantic_diff.graph
        data = {
            "schema_version": compiler.SCHEMA_VERSION, "authority": "navigation_only",
            "source_commit": "c" * 40, "worktree": True, "inputs_sha256": {"source.qmd": "1" * 64},
            "coverage": {"unresolved": 0}, "unresolved": [],
            "nodes": [{"id": "source", "title": "A report"}, {"id": "claim:1"}, {"id": "claim:2"}],
            "edges": [{"from": "source", "to": "claim:1", "predicate": "discusses",
                       "origin": {"locator": "Section 3"}, "qualifiers": {"scope": "finite"}}],
        }
        if change:
            change(data)
        data["snapshot_id"] = "0" * 64 if bad_digest else hashlib.sha256(compiler.json_bytes(data)).hexdigest()
        out = Path(self.temp.name) / name
        out.write_bytes(gzip.compress(compiler.json_bytes(data), mtime=mtime))
        return out

    def test_input_drift_and_compression_do_not_imply_record_changes(self):
        first = self.snapshot("before")
        changed = self.snapshot("after", change=lambda d: d["inputs_sha256"].update({"source.qmd": "2" * 64}))
        result = self.compare(first, changed)
        self.assertTrue(result["same_graph_payload"])
        self.assertEqual(list(result["changed_inputs"]), ["source.qmd"])
        self.assertNotEqual(result["before"]["snapshot_id"], result["after"]["snapshot_id"])
        repacked = self.compare(first, self.snapshot("repacked", mtime=7))
        self.assertTrue(repacked["same_graph_payload"])
        self.assertEqual(repacked["before"]["snapshot_id"], repacked["after"]["snapshot_id"])
        self.assertNotEqual(repacked["before"]["file_sha256"], repacked["after"]["file_sha256"])

    def test_equal_counts_can_hide_a_different_claim_or_qualification(self):
        first = self.snapshot("before")
        for update in ({"to": "claim:2"}, {"qualifiers": {"scope": "general"}}, {"origin": {"locator": "Section 9"}}):
            with self.subTest(update=update):
                changed = self.snapshot("after", change=lambda d: d["edges"][0].update(update))
                result = self.compare(first, changed)
                self.assertFalse(result["same_graph_payload"])
                self.assertFalse(result["nodes"]["modified"])
                for side in ("added", "removed"):
                    self.assertEqual(result["relationships"][side][0]["count"], 1)
                self.assertIn("claim:1", book.book_semantic_diff.graph_markdown(result))

    def test_duplicate_relationship_and_changed_node_are_both_reported(self):
        def alter(data):
            data["edges"].append(data["edges"][0])
            data["nodes"][0]["title"] = "Revised"
            data["unresolved"].append({"owner": "source", "reason": "missing page"})

        result = self.compare(self.snapshot("before"), self.snapshot("after", change=alter))
        self.assertEqual(result["nodes"]["modified"], {"source": ["title"]})
        self.assertEqual(result["relationships"]["added"][0]["count"], 1)
        self.assertEqual(result["unresolved"]["added"][0]["count"], 1)

    def test_invalid_snapshot_duplicate_id_and_absent_endpoint_are_rejected(self):
        first = self.snapshot("before")
        for invalid in (self.snapshot("bad", bad_digest=True),
                        self.snapshot("duplicate", change=lambda d: d["nodes"].append(d["nodes"][0])),
                        self.snapshot("missing", change=lambda d: d["edges"][0].update(to="absent"))):
            with self.assertRaises(ValueError):
                self.compare(first, invalid)

    def test_graph_command_is_independent_of_git_and_refuses_mixed_selectors(self):
        path = str(self.snapshot("entry"))
        args = ["book.py", "semantic-diff", "--graphs", path, path]
        with patch.object(sys, "argv", args + ["--format", "json"]), contextlib.redirect_stdout(io.StringIO()) as out:
            book.main()
        self.assertTrue(json.loads(out.getvalue())["same_graph_payload"])
        for selector in ("--chapter", "--source", "--head", "--base"):
            with patch.object(sys, "argv", args + [selector, "x"]), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    book.main()


class PublicStatusScopeTests(unittest.TestCase):
    def test_partial_render_preserves_distinct_hits_and_collapses_identical_section_rows(self):
        from finalize_public_reading_routes import index_projection

        target = "chapters/example.html"
        raw = {"objectID": target + "#chapter-status", "href": target + "#chapter-status",
               "text": "Current review"}
        projected = dict(raw, href=target + "?view=ai#chapter-status", asi_scope="reading")
        # Separate claim citations can legitimately share an evidence identifier.
        proof = {"objectID": "asi-evidence:proof", "href": "claims.html#proof", "text": "Claim A"}
        entries = [proof, dict(proof, text="Claim B")]
        source = [projected, raw, dict(raw, text="Another review")]
        result = index_projection(Path("."), "search.json", entries, source=source)
        self.assertEqual(json.loads(result), entries + [projected, dict(projected, text="Another review")])
        self.assertEqual(result, index_projection(Path("."), "search.json", entries, source=json.loads(result)))
        self.assertNotIn("asi_scope", raw)

    def test_rerender_replaces_stale_search_excerpt_only_for_the_matching_section(self):
        from finalize_public_reading_routes import index_projection

        def render(rows):
            return json.loads(index_projection(Path("."), "search.json", [], source=rows))

        url = "chapters/generation.html#source-crosswalk"
        raw = {"objectID": url, "href": url, "text": "Unreviewed"}
        other = dict(raw, objectID="separate-hit", text="Different citation")
        second = {k: v.replace("generation", "economics") for k, v in raw.items()}
        saved = render([raw, other, second])
        fresh = [dict(raw, text="Reviewed"), dict(raw, text="Another passage")]
        for sequence in (saved + fresh, fresh + saved):
            with self.subTest(fresh_first=sequence[0] == fresh[0]):
                result = render(sequence)
                self.assertCountEqual(result, render([other, second] + fresh))
                self.assertEqual(render(result), result)
                # A subsequent correction replaces both earlier excerpts.
                self.assertCountEqual(render(result + [raw]), saved)

    def test_work_order_and_roadmap_cross_links_are_stable_on_a_clean_render(self):
        import finalize_public_reading_routes as routes

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir()
            site = root / "_site"
            (site / "docs").mkdir(parents=True)
            sources = (routes.LOG, routes.ROADMAP)
            with patch.object(routes, "ROOT", root):
                for source, target in zip(sources, reversed(sources)):
                    label = f"[Return]({Path(target).name}#scope)"
                    (root / source).write_text(label)
                    initial = routes.log_projection(site, "a" * 40, set(sources), source=source)
                    self.assertIn(label, initial)
                    (site / target).touch()
                    self.assertEqual(initial, routes.log_projection(site, "a" * 40, set(sources), source=source))
                    (site / target).unlink()

    def test_roadmap_uses_the_current_site_and_identifies_local_only_references(self):
        import finalize_public_reading_routes as routes

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            site = root / "_site"
            (site / "chapters").mkdir(parents=True)
            (site / "chapters/example.html").touch()
            (root / "docs").mkdir()
            (root / "docs/new.md").touch()
            (root / "docs/changed.md").touch()
            source = root / routes.ROADMAP
            source.write_text("[Case](../chapters/example.qmd#block) [New](new.md) "
                              "[Revised](changed.md#trace) [History](earlier.md#data)")
            with patch.object(routes, "ROOT", root):
                def render():
                    return routes.log_projection(site, "a" * 40, {"docs/earlier.md", "docs/changed.md"},
                                                 source=routes.ROADMAP, changed=frozenset({"docs/changed.md"}))

                result = render()
                self.assertIn("[Case](../chapters/example.html#block)", result)
                self.assertIn("working copy `docs/new.md`", result)
                self.assertIn("working copy `docs/changed.md#trace`", result)
                self.assertIn("a" * 40 + "/docs/earlier.md#data", result)
                source.write_text("Updated\n" + source.read_text())
                self.assertEqual("Updated\n" + result, render())
                for broken in ("missing.md", "../../outside.md"):
                    source.write_text(f"[Missing]({broken})")
                    with self.assertRaises(ValueError):
                        render()

    def test_detects_source_rows_rendered_as_plain_lines(self):
        from validate_live_human_view import rendered_class_counts

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "chapter.html"
            good = ('<div class="asi-human-only"><div class="line-block">A poem<br>More text</div>'
                    '<table><tr><td><code>paper</code></td><td>Passage-reviewed comparator: '
                    'a comparison</td></tr></table></div>')
            path.write_text(good)
            errors = []
            self.assertEqual(rendered_class_counts(path, errors)["asi-human-only"], 1)
            self.assertEqual(errors, [])
            path.write_text(good + '<div class="other line-block"><code>one</code> | Metadata-first '
                            'comparator: earlier note | limit |<br/><code>two</code> | '
                            'Passage-reviewed comparator: reviewed | limit |<br/><code>three</code> | '
                            '<strong>Source note only</strong> · note | limit |</div>')
            rendered_class_counts(path, errors)
            self.assertEqual([e.split("outside a table for ")[-1] for e in errors], ["one", "two", "three"])

    def test_two_author_papers_can_share_a_claim_and_section_number(self):
        from validate_live_human_view import paper_link_errors

        mappings = [{"source_id": name, "paper_review": {"sections": ["5.4"]},
                     "passage_refs": [f"papers/{name}.qmd#records"]} for name in ("first", "second")]
        book = {"parts": [{"chapters": [{"id": "chapter", "claim_source_mappings": mappings}]}]}
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            (site / "papers").mkdir()
            (site / "appendices").mkdir()
            matrix = site / "appendices/C_claim_evidence_matrix.html"
            for name in ("first", "second"):
                (site / f"papers/{name}.html").write_text(
                    '<main><section id="records"><h4 data-anchor-id="records">5.4 Records</h4></section></main>')
            row = ('<main><table><tr><td id="chapter.core"><a href="../papers/first.html#records">§5.4</a>'
                   '<a href="../papers/second.html#records">§5.4</a></td></tr></table></main>')
            matrix.write_text(row)
            self.assertEqual([], paper_link_errors(site, book))
            matrix.write_text(row.replace("second.html", "first.html"))
            self.assertEqual(2, len(paper_link_errors(site, book)))

    def test_direct_paper_link_can_fail_with_a_correct_matrix(self):
        from validate_live_human_view import paper_link_errors

        mapping = {"source_id": "work", "paper_review": {"sections": ["4.3"]},
                   "passage_refs": ["papers/work.qmd#coverage"]}
        chapter = {"id": "chapter", "file": "chapters/chapter.qmd", "claim_source_mappings": [mapping]}
        structure = {"parts": [{"chapters": [chapter]}]}
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            for subdir in ("appendices", "papers", "chapters"):
                (site / subdir).mkdir()
            (site / "appendices/C_claim_evidence_matrix.html").write_text(
                '<main><table><tr><td id="chapter.core"><a href="../papers/work.html#coverage">'
                '§4.3</a></td></tr></table></main>')
            (site / "papers/work.html").write_text(
                '<main><section id="coverage"><h3 data-anchor-id="coverage">4.3 Coverage</h3></section></main>')
            page = site / "chapters/chapter.html"
            for suffix in ("html", "html#coverage", "qmd#coverage", "html#other"):
                page.write_text('<aside><a href="../papers/work.qmd">sidebar</a></aside>'
                                f'<main><a href="../papers/work.{suffix}">paper</a></main>')
                errors = paper_link_errors(site, structure)
                if suffix in ("html", "html#coverage"):
                    self.assertEqual([], errors)
                else:
                    self.assertIn(f"incorrect direct paper link papers/work.{suffix}", errors[0])

    def test_paper_link_needs_exact_claim_and_numbered_target(self):
        from validate_live_human_view import paper_link_errors

        mapping = {"source_id": "work", "paper_review": {"sections": ["4.3"]},
                   "passage_refs": ["papers/work.qmd#coverage"]}
        structure = {"parts": [{"chapters": [{"id": "chapter", "claim_source_mappings": [mapping]}]}]}
        matrix = ('<main><table><tr><td><code id="chapter.core">claim</code></td>'
                  '<td><a href="../papers/work.html#coverage">§4.3</a></td></tr></table></main>')
        paper = ('<main><section id="coverage"><h3 data-anchor-id="coverage">'
                 '4.3 Coverage</h3></section></main>')
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            table = site / "appendices/C_claim_evidence_matrix.html"
            target = site / "papers/work.html"
            table.parent.mkdir()
            target.parent.mkdir()
            table.write_text(matrix)
            target.write_text(paper)
            self.assertEqual([], paper_link_errors(site, structure))
            for before, after in (("chapter.core", "other.core"), ("#coverage", "#other")):
                table.write_text(matrix.replace(before, after))
                self.assertTrue(paper_link_errors(site, structure))
            table.write_text(matrix)
            for changed in (paper + paper, paper.replace("4.3", "4.30"), paper.replace("coverage", "other")):
                target.write_text(changed)
                self.assertTrue(paper_link_errors(site, structure))

    def test_rendered_index_checks_totals_and_exact_open_uses(self):
        from validate_live_human_view import coverage_link_errors

        chapter = {"id": "test", "file": "chapters/test.qmd", "source_ids": ["a", "b", "c"],
                   "claim_source_mappings": [{"source_id": "b"}, {"source_id": "c",
                       "passage_review_state": "complete", "passage_refs": ["sources/source_notes/c.md"]}]}
        structure = {"parts": [{"chapters": [chapter]}]}
        good = """<main><section id="coverage-test">
            <p>3 assigned · 2 mapped · 1 with a recorded passage review</p>
            <p>Reviews that cite only local notes — 1.</p>
            <p>No claim mapping (1) — <a href="#record-a">a</a>.</p>
            <p>Mapped, passage review open (1) — <a href="#record-b">b</a>.</p>
            <a href="../chapters/test.html">Chapter</a>
            <a href="C_claim_evidence_matrix.html#test.core">Claim</a>
            </section><span id="record-a"></span><span id="record-b"></span></main>"""
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            page = site / "appendices/A_source_matrix.html"
            page.parent.mkdir()
            page.write_text(good)
            self.assertEqual([], coverage_link_errors(site, structure))
            for old, new in (("2 mapped", "3 mapped"), ("notes — 1", "notes — 0"),
                             ("#record-b", "#record-a"), ("test.core", "other.core"),
                             ("test.html", "other.html"), ('id="record-b"', 'id="record-a"'),
                             ("coverage-test", "coverage-other"), (">a</a>", ">b</a>")):
                with self.subTest(old=old):
                    page.write_text(good.replace(old, new))
                    self.assertTrue(coverage_link_errors(site, structure))

    def test_chapter_shortcuts_are_local_repeatable_and_removed_when_review_is_withdrawn(self):
        from finalize_public_reading_routes import chapter_readings
        from validate_live_human_view import chapter_reading_errors
        from tempfile import TemporaryDirectory
        from pathlib import Path
        chapter = {"id": "test", "file": "chapters/test.qmd", "claim_source_mappings": [
            {"source_id": "paper", "passage_correction": {"basis": "paper"}},
            {"source_id": "notes", "author_reading": {"basis": "author_note"}},
            {"source_id": "pending"},
        ]}
        structure = {"parts": [{"chapters": [chapter]}]}
        inventory = {"paper": {"citation_label": "A & B"}, "notes": {"title": "<Example>"}}
        body = '<main><h2 data-anchor-id="source-crosswalk">Sources</h2><table></table></main>'
        result = chapter_readings(body, chapter, inventory)
        self.assertIn("A &amp; B", result)
        self.assertIn("&lt;Example&gt;", result)
        self.assertEqual(result, chapter_readings(result, chapter, inventory))
        for bad in ("", body + body):
            with self.assertRaises(ValueError):
                chapter_readings(bad, chapter, inventory)
        with TemporaryDirectory() as folder:
            site = Path(folder)
            page = site / "chapters/test.html"
            page.parent.mkdir()
            page.write_text(result)
            self.assertEqual([], chapter_reading_errors(site, structure))
            for bad in (result.replace("reading-paper", "reading-other"),
                        result.replace("H_external_sources", "G_corben_source_corpus"),
                        result.replace("<main>", "<aside>"), result + result, body):
                page.write_text(bad)
                self.assertTrue(chapter_reading_errors(site, structure))
            chapter["claim_source_mappings"] = []
            self.assertEqual(body, chapter_readings(result, chapter, inventory))
            page.write_text(body)
            self.assertEqual([], chapter_reading_errors(site, structure))

    def test_rendered_readings_require_matching_chapter_links_in_both_directions(self):
        from validate_live_human_view import reading_link_errors

        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            (site / "appendices").mkdir()
            matrix = site / "appendices/C_claim_evidence_matrix.html"
            guide = site / "appendices/H_external_sources.html"
            matrix_html = ('<main><table><tr><td><code id="test.core">claim</code></td>'
                           '<td><a href="H_external_sources.html#reading-paper">passage</a></td></tr></table></main>')
            guide_html = ('<main><section id="reading-paper"><p><a href="https://example.org/v2">PDF p.&nbsp;4</a>'
                          ' The score changed.</p><ul><li><a href="../chapters/test.html">Test</a> Try a tie.'
                          ' <a href="C_claim_evidence_matrix.html#test.core">Check limits</a></li></ul></section></main>')
            mapping = {"source_id": "paper", "passage_refs": ["https://example.org/v2"],
                       "passage_review_note": "Try a tie.", "passage_correction": {
                           "location": "PDF p. 4", "basis": "paper", "finding": "The score changed."}}
            structure = {"parts": [{"chapters": [{"id": "test", "file": "chapters/test.qmd",
                                                  "claim_source_mappings": [mapping]}]}]}
            review = mapping.pop("passage_correction")
            for key in ("passage_correction", "external_reading"):
                mapping[key] = review
                matrix.write_text(matrix_html)
                guide.write_text(guide_html)
                self.assertEqual([], reading_link_errors(site, structure))
                for old, new in (("example.org/v2", "example.org/v1"), ("test.core", "other.core"),
                                 ("PDF p.&nbsp;4", "PDF p. 5"), ("test.html", "wrong.html"),
                                 ("Try a tie.", "The result always holds."), ("score changed", "score stayed flat"),
                                 ('<main>', '<main><i id="reading-paper"></i>')):
                    with self.subTest(old=old):
                        guide.write_text(guide_html.replace(old, new))
                        self.assertTrue(reading_link_errors(site, structure))
                guide.write_text(guide_html)
                matrix.write_text('<nav><a href="H_external_sources.html#reading-paper">Index</a></nav>'
                                  + matrix_html.replace("#reading-paper", "#wrong"))
                self.assertTrue(reading_link_errors(site, structure))
                matrix.unlink()
                self.assertTrue(reading_link_errors(site, structure))
                del mapping[key]

    def test_opening_count_excludes_metadata_hidden_material_and_duplicate_body(self):
        from validate_live_human_view_status_ledger import orientation_words

        lead = "---\ntitle: a long title\n---\n## A heading\n[Shared lead](#link-body)\n"
        bridge = "**Concrete lens.** New case.\n\nTry this."
        for boundary in ("## Chapter status\n", "::: {.asi-human-only}\n", "```python\n", "~~~\n"):
            text = lead + "<!-- private note -->\n" + boundary + "hidden words\n" + bridge
            self.assertEqual(orientation_words(text, bridge), 6)

    def test_technical_order_and_limits_survive_a_later_inventory(self):
        from validate_chapter_dod import REQUIRED_SECTIONS as headings, section_order_ok, SECTION_REQUIRED_PATTERNS

        lead = "[Evidence](#chapter-status)\n::: {.asi-human-only}\n## Human Reading Path\nCase\n:::\n"
        order = headings[2:-2] + headings[:2] + headings[-2:]
        source = lead + "\n".join(order)
        self.assertTrue(section_order_ok(source, order))
        self.assertFalse(section_order_ok(source.replace("#chapter-status", "#absent"), order))
        for i in (0, 3, len(order) - 4, len(order) - 3):
            broken = order.copy()
            broken[i], broken[i + 1] = broken[i + 1], broken[i]
            self.assertFalse(section_order_ok(lead + "\n".join(broken), broken))
        checks = dict(SECTION_REQUIRED_PATTERNS["## Mature Research Target"])
        limit = checks["not current result"]
        for phrase in ("The core remains at `argument`.", "This remains an architectural target."):
            self.assertRegex(phrase, limit)
        self.assertNotRegex("The system meets the architectural target.", limit)

    def test_lens_uses_the_whole_paragraph_and_leaves_the_prose_intact(self):
        from validate_human_reading_paths import concrete_lens, reader_narrative_text

        lens = "**Concrete lens.** A grant covers one repository\nbut the write targets two."
        narrative = "Which write must wait?\nInspect the grant before acting."
        text = "## Human Reading Path\n\n" + lens + "\n\n" + narrative
        self.assertEqual(concrete_lens(text), "A grant covers one repository but the write targets two.")
        self.assertEqual(reader_narrative_text(text), narrative.replace("\n", " "))
        self.assertEqual(concrete_lens(text + "\n\n" + lens), "")
        self.assertEqual(concrete_lens("**Concrete lens.**\n\n" + narrative), "")
        self.assertEqual(reader_narrative_text(lens), "")

    def test_reader_bridge_retains_exact_product_target(self):
        from validate_human_reading_paths import expected_reader_prose

        original = "Check [the result](../products/cases.html#first) and [scope](#scope)."
        expected = expected_reader_prose(original, "https://example.org/book/")
        self.assertEqual(expected, "Check [the result](https://example.org/book/products/cases.html#first) and [scope](#scope).")
        self.assertNotEqual(expected_reader_prose(original.replace("#first", "#last"), "https://example.org/book"), expected)

    def test_bridge_can_lead_only_with_an_immediate_evidence_route(self):
        from validate_human_reading_paths import extract_human_blocks, heading_order_ok

        status = "## Chapter status\n"
        guard = "## Drafting guardrail\n"
        problem = "## Problem\n"
        bridge = "::: {.asi-human-only}\n## Human Reading Path\nAn example.\n:::\n"
        link = "[Inspect evidence](#chapter-status)"
        def valid(text):
            return heading_order_ok(text, extract_human_blocks(text)[0])

        self.assertTrue(valid(status + guard + bridge + problem))
        self.assertTrue(valid(link + "\n" + bridge + problem + status + guard))
        for invalid in ("", "!" + link, "`" + link + "`", "<!-- " + link + " -->",
                        "```\n" + link + "\n```", link.replace("status", "stats")):
            self.assertFalse(valid(invalid + "\n" + bridge + problem + status + guard))
        for invalid in (bridge + problem + guard, bridge + problem + guard + status,
                        problem + bridge + status + guard, status + bridge + problem + guard,
                        bridge + problem + status + status + guard, bridge + status + guard + problem):
            self.assertFalse(valid(link + "\n" + invalid))

    def test_reading_mode_requires_the_overlay_once_before_use(self):
        from validate_reading_mode_toggle import reader_include_error

        nav = "assets/search-navigation.html"
        overlay = "assets/reader-overlays.html"
        toggle = "assets/reading-mode.html"
        def config(files):
            return json.dumps({"format": {"html": {"include-after-body": files}}})

        for valid in ([nav, overlay, toggle], [overlay, toggle], [overlay, nav, toggle]):
            self.assertIsNone(reader_include_error(config(valid)))
        for invalid in ([nav, toggle, overlay], [toggle], [overlay], [overlay, overlay, toggle],
                        [overlay, toggle, toggle], None, toggle):
            self.assertIsNotNone(reader_include_error(config(invalid)))
        self.assertIsNotNone(reader_include_error(config([overlay, toggle]).replace("html", "pdf")))
        self.assertIsNotNone(reader_include_error("# " + config([overlay, toggle])))

    def test_transition_counts_by_collection_identity_and_effect(self):
        import build_canonical_public_status as status

        rows = json.loads(status.CLAIM_IDENTITY_GRAPH.read_bytes())["records"]
        self.assertEqual(len(rows), 115)
        self.assertEqual(len({r["transition_id"] for r in rows}), len(rows))
        collections = Counter()
        upward = Counter()
        matrix = Counter()
        for row in rows:
            path = status.ROOT / row["transition_path"]
            data = path.read_bytes()
            record = json.loads(data)
            self.assertEqual(hashlib.sha256(data).hexdigest(), row["transition_sha256"])
            self.assertEqual(record["transition_id"], row["transition_id"])
            self.assertEqual(record["transition_validity_state"], "review_accepted")
            self.assertEqual(record["review_status"], "accepted")
            expected = (
                "exact_transition_record_subject_to_registry_reconciliation"
                if row["primary_relation"] == "atom" else "none"
            )
            self.assertEqual(row["parent_support_state_effect"], expected)
            effect = record["transition_effect"]
            collections[path.parent.name] += 1
            if effect == "upward":
                upward[path.parent.name] += 1
            matrix[row["primary_relation"], effect] += 1
        self.assertEqual(collections, {
            "v1_0_measured": 3, "v1_x_measured": 51, "v1_0_pilot": 26,
            "post_v2": 3, "post_v2_1": 6, "post_v2_3": 26,
        })
        self.assertEqual(upward, {"v1_0_measured": 3, "v1_x_measured": 11, "post_v2_3": 11})
        self.assertEqual(matrix, {
            ("atom", "upward"): 2, ("atom", "no_change"): 23,
            ("subclaim_of", "upward"): 19, ("subclaim_of", "no_change"): 42,
            ("proxy_for", "upward"): 4, ("proxy_for", "no_change"): 22,
            ("proxy_for", "refuted"): 3,
        })
        self.assertCountEqual([p.name for p in status.TRANSITION_DIRS], ["v1_0_measured", "v1_x_measured"])
        self.assertEqual(status.accepted_transition_counts(), (14, 40))


class ChapterComparisonTests(unittest.TestCase):
    def reader(self, *chapters, bibliography=()):
        docs = {"book_structure.json": {"parts": [{"chapters": list(chapters)}]}}
        if bibliography is not None:
            docs["sources/bibliographic_metadata.json"] = bibliography

        def read(path):
            self.assertIn(path, ("book_structure.json", "sources/bibliographic_metadata.json"))
            return json.dumps(docs[path]).encode() if path in docs else None

        return read

    def example(self):
        return {
            "id": "reader", "title": "Reader", "file": "chapters/reader.qmd",
            "evidence_level": "argument", "core_claim": "The second reader could catch an error.",
            "source_ids": ["one", "two"],
            "claim_source_mappings": [
                {"source_id": "two", "mapped_support": "Two observations", "limits": "Same group",
                 "passage_refs": ["paper#methods", "paper#findings"]},
            ],
        }

    def compare(self, left, right):
        return book.book_semantic_diff.compare_chapter("earlier", left, "worktree", right, "reader")

    def test_assigning_a_source_and_linking_a_claim_are_separate(self):
        old = self.example()
        new = self.example()
        new["claim_source_mappings"].append({"source_id": "one", "limits": "One study"})
        review = self.compare(self.reader(old), self.reader(new))
        self.assertEqual(review["before"]["unmapped"], ["one"])
        self.assertEqual(review["after"]["unmapped"], [])
        change, = review["changes"]
        self.assertEqual((change["id"], change["change"]), ("mapping:one", "added"))
        self.assertNotIn("url", change["sources"]["after"])

    def test_compare_by_identity_with_exact_pointers_and_edition(self):
        before, after = self.example(), self.example()
        after["source_ids"].reverse()
        after["claim_source_mappings"][0]["passage_refs"].reverse()
        other = dict(self.example(), id="unrelated")
        self.assertFalse(self.compare(self.reader(before), self.reader(other, after))["changes"])
        after["minimal_implementation"] = "Run both readers."
        after["claim_source_mappings"][0]["limits"] = "One paper"
        old = self.reader(before, bibliography=[{"id": "two", "version_used": "v1"}])
        new = self.reader(other, after, bibliography=[{"id": "two", "version_used": "v2"}])
        changes = {c["id"]: c for c in self.compare(old, new)["changes"]}
        self.assertEqual(set(changes), {"mapping:two", "chapter:reader", "citation:two"})
        self.assertEqual(set(changes["chapter:reader"]["fields"]), {"minimal_implementation"})
        self.assertEqual(changes["citation:two"]["fields"]["version_used"], {"before": "v1", "after": "v2"})
        row = changes["mapping:two"]
        self.assertEqual(row["fields"], {"limits": {"before": "Same group", "after": "One paper"}})
        for ix, side in enumerate(("before", "after")):
            self.assertEqual(row["sources"][side]["pointer"], f"/parts/0/chapters/{ix}/claim_source_mappings/0")

    def test_absent_index_cannot_establish_a_citation_removal(self):
        item = self.example()
        old = self.reader(item, bibliography=[{"id": "one", "version_used": "v1"}])
        review = self.compare(old, self.reader(item, bibliography=None))
        self.assertFalse(review["changes"])
        self.assertEqual(review["missing_registries"]["after"], ["sources/bibliographic_metadata.json"])
        self.assertIn("Missing registries", book.book_semantic_diff.markdown(review))

    def test_removal_preserves_the_old_location(self):
        review = self.compare(self.reader(self.example()), self.reader())
        self.assertIsNone(review["after"])
        self.assertIn("Chapter absent", book.book_semantic_diff.markdown(review))
        self.assertTrue(all(row["change"] == "removed" for row in review["changes"]))
        row, = (c for c in review["changes"] if c["id"] == "mapping:two")
        self.assertIn("/earlier/book_structure.json", row["sources"]["before"]["url"])

    def test_unknown_chapter_or_ambiguous_mapping_cannot_give_a_clean_report(self):
        good = self.example()
        row = good["claim_source_mappings"][0]
        for bad in (self.reader(good, good), self.reader(dict(good, source_ids=["two", "two"])),
                    self.reader(dict(good, claim_source_mappings=[row, row])),
                    self.reader(dict(good, source_ids=["one"])), lambda path: None):
            with self.assertRaises(ValueError):
                self.compare(self.reader(good), bad)
        with self.assertRaises(ValueError):
            self.compare(self.reader(), self.reader())


    def test_owner_diff_distinguishes_reformatting_changes_and_relative_order(self):
        compare = book.book_semantic_diff.compare_owners
        a = self.example()
        b = dict(a, id="new")
        c = dict(a, id="later")
        original = self.reader(a, c)
        def formatted(path):
            return json.dumps(json.loads(original(path)), indent=4, sort_keys=True).encode()
        result = compare("a", original, "b", formatted)
        self.assertTrue(result["same_manifest_data"])
        self.assertNotEqual(result["before_sha256"], result["after_sha256"])
        current = self.reader(b, a, dict(c, evidence_level="study"))
        result = compare("a", original, "b", current)
        self.assertFalse(result["same_manifest_data"])
        self.assertEqual(result["added"], ["new"])
        self.assertEqual(result["reordered"], [])
        self.assertEqual(result["changed"], {"later": ["evidence_level"]})
        result = compare("a", current, "b", self.reader(c, b))
        self.assertEqual(result["removed"], ["reader"])
        self.assertEqual(set(result["reordered"]), {"new", "later"})

    def test_changed_scope_and_null_field_are_visible(self):
        before = dict(self.example(), failure_modes=["late"], open_evidence_gaps=["unmeasured"], flag=False)
        after = dict(before, open_evidence_gaps=[], failure_modes=["early"], draft_maturity=None, flag=0)
        report = self.compare(self.reader(before), self.reader(after))
        delta, = report["changes"]
        self.assertEqual(set(delta["fields"]), {"open_evidence_gaps", "failure_modes", "draft_maturity", "flag"})
        self.assertEqual(delta["fields"]["draft_maturity"]["present"], "after")
        text = book.book_semantic_diff.markdown(report)
        self.assertIn("claim decision", text)
        self.assertIn("failure conditions", text)

    def test_chapter_text_keeps_whitespace_and_meaning_changes_visible(self):
        compare = book.book_semantic_diff.chapter_text
        first = lambda path: b"## Claim\nOne test passed.\n"
        second = lambda path: b"## Claim\n  One test passed.\n"
        report = compare(first, second, "reader")
        self.assertEqual(report["status"], "whitespace")
        self.assertEqual(report["spans"], [{"before": [2, 2], "after": [2, 2]}])
        report = compare(first, lambda path: b"## Claim\nOne test failed.\n", "reader")
        self.assertEqual(report["status"], "edited")
        self.assertEqual(compare(first, first, "reader")["status"], "identical")
        self.assertEqual(compare(first, lambda path: None, "reader")["status"], "removed")
        with self.assertRaises(ValueError):
            compare(first, second, "not/a/chapter")

    def test_added_and_removed_sources_stay_visible_even_at_equal_counts(self):
        old = self.example()
        new = self.example()
        new["source_ids"][0] = "three"
        result = self.compare(self.reader(old), self.reader(new))
        self.assertEqual(result["before"]["assigned"], result["after"]["assigned"])
        self.assertEqual(result["added_sources"], ["three"])
        self.assertEqual(result["removed_sources"], ["one"])
        text = book.book_semantic_diff.markdown(result)
        self.assertIn("Added sources — `three`", text)
        self.assertIn("Removed sources — `one`", text)


class ContributorCommandTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.path = self.root / "registry.json"
        self.registry = {"tier_order": ["pr", "deep", "release"], "execution_defaults": {
            "depends_on": ["base-gate"], "review_state": "unreviewed", "historical_mode": "unreviewed", "side_effects": "unreviewed"},
            "units": [{"id": "consumer", "script": "check.py", "args": [], "execution_tier": "release", "input_artifacts": ["output.json"]}],
            "current_projections": [{"id": "owner", "mode": "generated", "inputs": ["chapters/*.qmd"],
                "outputs": ["output.json"], "depends_on": [], "checks": ["consumer"], "rebuild": ["python3", "builder.py"]}]}
        self.path.write_text(json.dumps(self.registry))

    def rejection(self, args):
        with patch.object(book, "ROOT", self.root), patch.object(book, "REGISTRY", self.path), \
             patch.object(book, "delegate") as delegate, patch.object(sys, "argv", ["book.py", *args]), \
             contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as caught:
                book.main()
            self.assertEqual(2, caught.exception.code)
            delegate.assert_not_called()

    def test_plan_reports_uncovered_paths_even_in_a_union(self):
        with patch.object(book, "ROOT", self.root), patch.object(book, "REGISTRY", self.path), \
             patch.object(sys, "argv", ["book.py", "plan", "--changed", "output.json",
                                       "--changed", "no-rule.md"]), contextlib.redirect_stdout(io.StringIO()) as out:
            book.main()
        records = json.loads(out.getvalue())["path_coverage"]
        self.assertEqual(["unmatched", "matched"], [r["status"] for r in records])
        self.assertEqual(["consumer"], records[1]["checks"])

    def test_unknown_coverage_cannot_expand_into_a_full_tier(self):
        self.rejection(["check", "--changed", "docs/unrelated.md"])

    def test_out_of_tier_check_is_not_silently_omitted(self):
        self.rejection(["check", "--changed", "chapters/new.qmd", "--tier", "pr"])

    def test_history_guide_does_not_offer_transaction_scripts_for_replay(self):
        with patch.object(book, "delegate") as delegate, patch.object(sys, "argv", ["book.py", "history"]), \
             contextlib.redirect_stdout(io.StringIO()) as output:
            book.main()
            delegate.assert_not_called()
        listing = json.loads(output.getvalue())
        self.assertEqual("docs/repository_map.md#historical-tools", listing["guide"])
        self.assertIn("## Historical tools", (book.ROOT / "docs/repository_map.md").read_text())
        for unit in listing["retained_history_checks"]:
            self.assertFalse(unit["script"].startswith("integrate_"))
            self.assertNotIn("--write", unit["args"])
        self.rejection(["history", "--select", "integrate_post_v2_1_manifest_sources.py"])

    def test_missing_history_points_to_custody_without_rebuilding(self):
        # Exercise only failure diagnostics. No outcomes are opened or reconstructed.
        for suffix, output, fields in (
            ("campaign_adjudication", "ADJ", 2),
            ("campaign_preregistration", "PREREG", 3),
            ("cycle_no_release_record", "OUT", 1),
            ("evidence_candidate_ledger", "LEDGER", 2),
            ("governance_tax_flagship_adjudication", "ADJ", 3),
            ("governance_tax_flagship_freeze", "PREREG", 3),
            ("handoff_reader_formats_evidence_renewal_terminal_record", "OUT", 1),
            ("protocol_preflight", "PREREG", 2),
            ("reader_html_release_record", "RECORD", 1),
        ):
            module = importlib.import_module("build_post_v2_3_" + suffix)
            missing = self.root / suffix
            with self.subTest(record=suffix), patch.object(module, output, missing), \
                 patch.object(module, "build", return_value=(None,) * fields), \
                 patch.object(sys, "argv", [module.__file__]), self.assertRaises(SystemExit) as error:
                module.main()
            self.assertIn(str(missing), str(error.exception))
            self.assertIn("docs/repository_map.md#historical-tools", str(error.exception))
            self.assertNotIn("--write", str(error.exception))
            self.assertFalse(missing.exists())

    def test_unreviewed_history_cannot_be_replayed_by_convenient_name(self):
        self.rejection(["history", "--select", "check.py"])

    def workflow(self):
        import yaml
        # The tiny checkout has no study manifests. Exercise the real builder
        # separately and give these fixtures its file-list interface.
        products = patch.object(book, "product_input_paths", return_value=[
            "sources/bibliographic_metadata.json", "scripts/research_bibliographies.py",
            "products/worked_source_locators.json"])
        self.products = products.start()
        self.addCleanup(products.stop)
        import current_support
        review = self.root / current_support.PATH
        review.parent.mkdir(parents=True, exist_ok=True)
        review.write_bytes(current_support.read_file(current_support.PATH))
        # html_inputs expands the real graph manifests before and after a run.
        for name, value in {
            "editions/reader_manuscript/current/manifest.json": {"units": []},
            "products/proof_declarations.json": [],
            "products/claim_citations.json": [],
            "evidence_quality/claim_identity_graph.json": {"records": []},
        }.items():
            target = self.root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(json.dumps(value))
        path = self.root / ".github/workflows/build-pages-artifact.yml"
        path.parent.mkdir(parents=True)
        steps = [{"name": script, "run": " ".join(["node" if script.endswith((".js", ".cjs")) else "python3", book.html_check_path(script), *args])}
                 for script, args in book.HTML_INTERFACES.items()]
        from validate_tested_artifact_deployment import BUNDLE_COMMANDS
        steps.append({"name": "Build and verify tested artifact", "run": "\n".join(BUNDLE_COMMANDS)})
        steps.insert(0, {"name": "Render", "run": book.HTML_RENDER})
        steps.insert(0, {"name": "Source", "run": "python3 scripts/validate_book.py"})
        path.write_text(yaml.safe_dump({"jobs": {"build": {"steps": steps}}}))
        return path

    def test_html_preview_reuses_workflow_and_explicit_local_mode_changes_only_clean_flags(self):
        self.workflow()
        site = self.root / "build/site"
        strict = book.html_plan(self.root, site, local=False)
        local = book.html_plan(self.root, site, local=True)
        self.assertEqual(13, len(strict["checks"]))
        for before, after in zip(strict["checks"], local["checks"]):
            self.assertEqual([arg for arg in before["args"] if arg != "--require-clean"], after["args"])
        browser = next(row for row in local["checks"] if row["script"] == "validate_live_human_view_browser.js")
        self.assertTrue({"--strict", "--all-chapters", "--all-viewports"} <= set(browser["args"]))
        self.assertEqual("ignored_outputs", browser["side_effects"])
        self.assertFalse(site.exists())

    def test_pages_workflow_plans_actual_post_render_checks(self):
        site = self.root / "build/site"
        rows = book.html_plan(book.ROOT, site, local=True)["checks"]
        self.assertEqual([row["script"] for row in rows], list(book.HTML_INTERFACES))
        args = {row["script"]: row["args"] for row in rows}
        self.assertEqual(args["validate_public_reading_routes_browser.js"], [str(site)])
        self.assertEqual(args["validate_short_courses.py"], ["--site", str(site)])
        for script in ("check_inference_routes.cjs", "check_inference_labs.cjs"):
            self.assertEqual(args[script], [str(site)])
            self.assertEqual(book.html_check_path(script), "tests/" + script)
        self.assertEqual(args["finalize_public_reading_routes.py"], ["--site", str(site), "--check"])

    def test_html_missing_duplicate_or_weakened_workflow_check_cannot_silently_pass(self):
        import yaml
        path = self.workflow()
        original = yaml.safe_load(path.read_text())
        import copy
        for kind in ("missing", "duplicate", "weakened", "unknown", "conditional", "ignored",
                     "no render", "two renders", "in-block unknown", "changed positional site"):
            data = copy.deepcopy(original)
            steps = data["jobs"]["build"]["steps"]
            if kind == "no render":
                steps.pop(1)
            elif kind == "two renders":
                steps.append(steps[1])
            elif kind == "in-block unknown":
                steps[1]["run"] += "\npython3 scripts/validate_new_layout.py"
            elif kind == "changed positional site":
                route = next(step for step in steps if "validate_public_reading_routes_browser.js" in step["run"])
                route["run"] = route["run"].replace(" _site", " --site _site")
            elif kind == "missing":
                steps.pop(-2)
            elif kind == "duplicate":
                steps.insert(-1, steps[-2])
            elif kind == "weakened":
                browser = next(step for step in steps if "validate_live_human_view_browser.js" in step["run"])
                browser["run"] = browser["run"].replace(" --strict", "")
            elif kind == "conditional":
                steps[-2]["if"] = "false"
            elif kind == "ignored":
                steps[-2]["continue-on-error"] = True
            else:
                steps.insert(-1, {"name": "New check", "run": "python3 scripts/validate_new_layout.py"})
            path.write_text(yaml.safe_dump(data))
            with self.assertRaises(ValueError):
                book.html_plan(self.root, self.root / "_site", local=True)

    def test_html_plan_checks_the_exact_bundle_boundary(self):
        import yaml
        path = self.workflow()
        original = yaml.safe_load(path.read_text())
        block = original["jobs"]["build"]["steps"][-1]
        run = block["run"]
        for change in ({"run": run.replace("-ISB", "-O")}, {"run": run.replace(" --sweep", "")},
                       {"run": run.replace("build/pages-tested/site", "_site")},
                       {"run": run + "\npython3 -ISB atlas/tests/unknown.py"},
                       {"if": "false"}, {"continue-on-error": True}):
            with self.subTest(change=change):
                original["jobs"]["build"]["steps"][-1] = {**block, **change}
                path.write_text(yaml.safe_dump(original))
                with self.assertRaisesRegex(ValueError, "tested bundle"):
                    book.html_plan(self.root, self.root / "_site", local=True)

    def diagnostic_fixture(self):
        self.workflow()
        site = self.root / "_site"
        (site / "status").mkdir(parents=True)
        (site / "index.html").write_text("first")
        (site / "status/canonical-public-status.json").write_text(json.dumps({
            "source_commit": "f" * 40, "build_timestamp": "2026-12-11T15:43:10Z",
            "deployment_channel": "latest", "build_context": "local_worktree", "source_tree_state": "dirty"}))
        planned = book.html_plan(self.root, site, local=True)
        with patch.object(book, "execute_guarded", return_value={"status": "passed", "diagnostic_id": "ok", "exit_code": 0}), \
             patch.object(book, "capability_error", return_value=None), contextlib.redirect_stdout(io.StringIO()):
            report = book.check_html(planned, self.root, site)
        saved, = (self.root / "build").glob("book-html-check-*/report.json")
        return site, saved, report

    def inspect_run(self, site, saved, head="f" * 40):
        with patch.object(book, "dependency_reviews", return_value={}), \
             patch.object(book.subprocess, "check_output", return_value=head), \
             patch.object(book, "execute_guarded", side_effect=AssertionError("inspection ran a check")):
            return book.html_diagnostic(self.root, site, saved)

    def test_doctor_separates_local_match_and_historical_deployment(self):
        site, saved, _ = self.diagnostic_fixture()
        receipts = self.root / "release_records"
        receipts.mkdir()
        for stage in ("pages_deployed", "pushed", "not_published"):
            (receipts / (stage + ".json")).write_text(json.dumps({"release_state": stage, "source_commit": "a" * 40}))
        report = self.inspect_run(site, saved)
        self.assertTrue(report["local_pass_matches"])
        self.assertEqual(report["remote_attestation"], "not_observed")
        self.assertEqual(report["historical_pages_receipts"],
                         [{"record": "pages_deployed.json", "source_commit": "a" * 40}])
        self.assertEqual(report["inspected_build"]["source_tree_state"], "dirty")
        self.assertFalse(self.inspect_run(site, saved, head="1" * 40)["local_pass_matches"])

    def test_doctor_reports_source_and_site_drift_separately(self):
        site, saved, _ = self.diagnostic_fixture()
        source = "chapters/added.qmd"
        (self.root / "chapters").mkdir()
        (self.root / source).write_text("new")
        first = self.inspect_run(site, saved)
        self.assertEqual(first["changed_since_run"], {"inputs": [source], "site": []})
        self.assertFalse(first["local_pass_matches"])
        (site / "index.html").write_text("other")
        (site / "extra.html").write_text("new")
        second = self.inspect_run(site, saved)
        self.assertEqual(second["changed_since_run"]["site"], ["extra.html", "index.html"])
        self.assertEqual(second["reported_result"], "pass")
        self.assertFalse(second["local_pass_matches"])

    def test_doctor_preserves_failures_timeouts_and_skips_and_rejects_false_success(self):
        site, saved, report = self.diagnostic_fixture()
        for status in ("failed", "timed_out", "cancelled", "not_run"):
            report["units"][-1].update(status=status, exit_code=None, diagnostic_id="interrupted")
            report["status"] = "fail"
            saved.write_text(json.dumps(report))
            result = self.inspect_run(site, saved)
            self.assertFalse(result["local_pass_matches"])
            self.assertEqual(result["failed_or_not_run"][0]["status"], status)
            report["status"] = "pass"
            saved.write_text(json.dumps(report))
            with self.assertRaisesRegex(ValueError, "conflicts"):
                self.inspect_run(site, saved)
        report["units"].pop()
        saved.write_text(json.dumps(report))
        with self.assertRaisesRegex(ValueError, "omits"):
            self.inspect_run(site, saved)

    def test_doctor_rejects_incomplete_requests_and_report_links(self):
        self.rejection(["doctor", "--html-report", "unknown"])
        self.rejection(["doctor", "--site", "_site"])
        site, saved, _ = self.diagnostic_fixture()
        link = saved.with_name("link.json")
        link.symlink_to(saved)
        with self.assertRaisesRegex(ValueError, "ordinary"):
            self.inspect_run(site, link)

    def test_doctor_keeps_review_deadlines_separate_from_historical_overrides(self):
        inventory = self.root / "ci/dependency_pin_inventory.json"
        schema = self.root / "schemas/ci_dependency_pin_inventory.schema.json"
        for path in (inventory, schema):
            path.parent.mkdir()
        schema.write_text("{}")
        inventory.write_text(json.dumps({
            "review_policy": {"warning_age_days": 75},
            "pins": [{"id": "example", "reviewed_on": "2026-07-10", "review_due_on": "2026-10-08"}],
        }))
        with patch("validate_ci_supply_chain_pins.validate_inventory", return_value=[]) as inspect, \
             patch.dict("os.environ", ASI_PIN_REVIEW_AS_OF="2026-07-10"):
            for observed, state in [("2026-09-22", "within_window"), ("2026-09-23", "due_soon"),
                                    ("2026-10-08", "due_soon"), ("2026-10-09", "expired")]:
                day = book.date.fromisoformat(observed)
                view = book.dependency_reviews(self.root, day)
                self.assertEqual(view["deadlines"][0]["state"], state)
                self.assertEqual(inspect.call_args.kwargs["as_of"], day)

    def test_doctor_no_current_pass_for_changed_plan_or_failed_recheck(self):
        site, saved, report = self.diagnostic_fixture()
        report["plan"]["workflow_sha256"] = "f" * 64
        saved.write_text(json.dumps(report))
        result = self.inspect_run(site, saved)
        self.assertFalse(result["same_plan"])
        self.assertFalse(result["local_pass_matches"])
        report.update(changed_inputs=None, input_recheck_error="missing", declared_inputs_and_site_unchanged=False)
        saved.write_text(json.dumps(report))
        with self.assertRaisesRegex(ValueError, "conflicts"):
            self.inspect_run(site, saved)
        report["status"] = "fail"
        saved.write_text(json.dumps(report))
        result = self.inspect_run(site, saved)
        self.assertEqual(result["input_recheck_error"], "missing")
        self.assertFalse(result["local_pass_matches"])

    def test_build_identity_distinguishes_source_and_deployment(self):
        from finalize_public_reading_routes import build_identity
        page = '<p id="edition-build">Unassembled</p><p>Stay the same</p>'
        status = {"source_commit": "c" * 40, "source_tree_state": "dirty",
                  "build_context": "local_worktree", "build_timestamp": "2026-12-11T14:33:27Z"}
        local = build_identity(page, status)
        self.assertIn("Local build with changes", local)
        self.assertIn(status["source_commit"], local)
        self.assertIn(status["build_timestamp"], local)
        self.assertTrue(local.endswith("<p>Stay the same</p>"))
        self.assertEqual(local, build_identity(local, status))
        status.update(source_commit="b" * 40, build_context="tested_commit", source_tree_state="clean")
        clean = build_identity(local, status)
        self.assertIn("Clean build from commit", clean)
        self.assertNotIn("c" * 40, clean)
        self.assertIn("remote verification require separate records", clean)
        self.assertEqual(build_identity(page, status), clean)

    def test_build_identity_rejects_ambiguous_pages_and_inconsistent_status(self):
        from finalize_public_reading_routes import build_identity
        page = '<p id="edition-build">Unassembled</p>'
        status = {"source_commit": "c" * 40, "source_tree_state": "clean",
                  "build_context": "tested_commit", "build_timestamp": "2026-12-11T14:33:27Z"}
        for template, change in [("", {}), (page * 2, {}), (page, {"source_tree_state": "dirty"}),
                                 (page, {"source_commit": "short"}), (page, {"build_context": "published"})]:
            with self.subTest(change=change, page=template), self.assertRaises(ValueError):
                build_identity(template, {**status, **change})

    def test_html_failed_check_retains_diagnostics_and_stops_dependents(self):
        self.workflow()
        site = self.root / "_site"
        site.mkdir()
        (site / "index.html").write_text("<html>fixture</html>")
        planned = book.html_plan(self.root, site, local=True)
        with patch.object(book, "execute_guarded", return_value={"status": "failed", "diagnostic_id": "fixture_rejection"}) as execute, \
             patch.object(book, "capability_error", return_value=None), contextlib.redirect_stdout(io.StringIO()):
            report = book.check_html(planned, self.root, site)
        self.assertEqual("fail", report["status"])
        self.assertEqual(1, execute.call_count)
        self.assertTrue(all(row["status"] == "not_run" for row in report["units"][1:]))
        self.assertTrue(report["declared_inputs_and_site_unchanged"])
        self.assertEqual(1, len(list((self.root / "build").glob("book-html-check-*/report.json"))))

    def test_html_site_drift_fails_even_when_all_checks_exit_zero(self):
        self.workflow()
        site = self.root / "_site"
        site.mkdir()
        index = site / "index.html"
        index.write_text("before")
        planned = book.html_plan(self.root, site, local=True)
        def mutate(*args, **kwargs):
            index.write_text("edited during checks")
            return {"status": "passed"}
        with patch.object(book, "execute_guarded", side_effect=mutate), patch.object(book, "capability_error", return_value=None), \
             contextlib.redirect_stdout(io.StringIO()):
            report = book.check_html(planned, self.root, site)
        self.assertEqual("fail", report["status"])
        self.assertFalse(report["declared_inputs_and_site_unchanged"])

    def test_html_inventory_includes_the_real_product_inputs(self):
        inputs = book.html_inputs(book.ROOT, [])
        for name in ("sources/bibliographic_metadata.json", "scripts/research_bibliographies.py",
                     "assets/skip-link.html", "assets/reading-mode.html",
                     "assets/search-navigation.html", "assets/reader-overlays.html",
                     "papers/library-filter.js", "papers/styles.scss", "papers/search-navigation.html",
                     "scripts/sync_paper_library.py", "papers/paper_library.json",
                     "products/worked_source_locators.json", "products/product_contracts.json",
                     "assets/study-case-browser.js", "experiments/researcher_search_transfer/results.json"):
            self.assertEqual(inputs[name], hashlib.sha256((book.ROOT / name).read_bytes()).hexdigest())
        self.assertNotIn("inputs/derived-status-consumed.json", inputs)
        with self.assertRaisesRegex(ValueError, "different checkout"):
            book.product_input_paths(self.root)

    def test_unreadable_product_inputs_at_finish_retain_failed_report(self):
        self.workflow()
        self.products.side_effect = [[], ValueError("missing product input: fixture.json")]
        site = self.root / "_site"
        site.mkdir()
        (site / "index.html").write_text("render")
        planned = book.html_plan(self.root, site, local=True)
        with patch.object(book, "execute_guarded", return_value={"status": "passed"}), \
             patch.object(book, "capability_error", return_value=None), contextlib.redirect_stdout(io.StringIO()):
            report = book.check_html(planned, self.root, site)
        path, = (self.root / "build").glob("book-html-check-*/report.json")
        self.assertEqual(report, json.loads(path.read_text()))
        self.assertEqual(report["status"], "fail")
        self.assertFalse(report["declared_inputs_and_site_unchanged"])
        self.assertTrue(report["site_unchanged"])
        self.assertIsNone(report["changed_inputs"])
        self.assertIn("fixture.json", report["input_recheck_error"])

    def test_html_report_binds_manuscript_and_policy_inputs_even_if_the_site_stays_fixed(self):
        self.workflow()
        site = self.root / "_site"
        site.mkdir()
        (site / "index.html").write_text("render")
        for rel in ("index.qmd", "preface.qmd", "docs/external_review_status.md", "assets/skip-link.html",
                    "sources/bibliographic_metadata.json", "scripts/research_bibliographies.py",
                    "products/worked_source_locators.json",
                    "appendices/C_claim_evidence_matrix.qmd", "sources/source_notes/first.md"):
            with self.subTest(path=rel):
                source = self.root / rel
                source.parent.mkdir(parents=True, exist_ok=True)
                source.write_text("earlier")
                planned = book.html_plan(self.root, site, local=True)
                def mutate(*args, **kwargs):
                    source.write_text("updated")
                    return {"status": "passed"}
                with patch.object(book, "execute_guarded", side_effect=mutate), patch.object(book, "capability_error", return_value=None), \
                     contextlib.redirect_stdout(io.StringIO()):
                    report = book.check_html(planned, self.root, site)
                self.assertEqual("fail", report["status"])
                self.assertIn(rel, report["input_sha256"])
                self.assertEqual([rel], report["changed_inputs"])
                self.assertTrue(report["site_unchanged"])
                self.assertIsNone(report["input_recheck_error"])
                self.assertFalse(report["declared_inputs_and_site_unchanged"])

    def test_html_site_links_are_rejected_before_any_browser_or_report_write(self):
        self.workflow()
        site = self.root / "_site"
        site.mkdir()
        (site / "index.html").symlink_to(self.path)
        with patch.object(book, "execute_guarded") as execute:
            with self.assertRaisesRegex(ValueError, "symlink"):
                book.check_html(book.html_plan(self.root, site, local=True), self.root, site)
        execute.assert_not_called()
        self.assertFalse((self.root / "build").exists())

    def test_added_manuscript_or_changed_reader_render_during_checks_invalidates_the_run(self):
        self.workflow()
        site = self.root / "_site"
        site.mkdir()
        (site / "index.html").write_text("unchanged site")
        rendered = self.root / "editions/reader_manuscript/current/_book"
        rendered.mkdir(parents=True)
        (rendered / "index.html").write_text("old render")
        planned = book.html_plan(self.root, site, local=True)
        def mutate(*args, **kwargs):
            (rendered / "index.html").write_text("changed render")
            manuscript = self.root / "chapters/new.qmd"
            manuscript.parent.mkdir(exist_ok=True)
            manuscript.write_text("new manuscript input")
            return {"status": "passed"}
        with patch.object(book, "execute_guarded", side_effect=mutate), patch.object(book, "capability_error", return_value=None), \
             contextlib.redirect_stdout(io.StringIO()):
            report = book.check_html(planned, self.root, site)
        self.assertEqual("fail", report["status"])
        self.assertFalse(report["declared_inputs_and_site_unchanged"])


if __name__ == "__main__":
    unittest.main()
