"""Check frozen artifact handling without invoking any page renderer."""

from contextlib import redirect_stdout
import hashlib
import importlib.util
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import warnings
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import reader_page_audit as pages
from book_rehearsal import workspace


class PageChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def test_reports_are_comparison_only(self):
        report = self.root / "review.json"
        original = b'{"errors":[],"count":1}'
        report.write_bytes(original)
        pages.verify_report(report, {"errors": [], "count": 1})
        for bad in ({"errors": [], "count": 2}, {"errors": ["failed"]}):
            with self.assertRaises(SystemExit):
                pages.verify_report(report, bad)
        self.assertEqual(report.read_bytes(), original)

    def test_supervised_text_and_failure_logs(self):
        with workspace(self.root) as work:
            self.assertEqual(pages.run(work, [sys.executable, "-c", "print(7)"]), "7\n")
            self.assertFalse(list(self.root.rglob("*.log")))
            with self.assertRaisesRegex(RuntimeError, "unit_rejected"):
                pages.run(work, [sys.executable, "-c", "raise SystemExit('rejected')"])
        self.assertFalse(work.exists())
        log, = self.root.rglob("stderr.log")
        self.assertIn("rejected", log.read_text())

    @unittest.skipUnless(importlib.util.find_spec("pypdf") and importlib.util.find_spec("PIL"),
                         "requires declared Reader audit packages")
    def test_saved_modes_and_interrupted_replays_preserve_prior_work(self):
        import validate_post_v2_3_reader_docx_disposition as docx
        import validate_post_v2_3_reader_pdf_disposition as pdf
        import audit_post_v2_3_reader_docx_artifact as docx_audit
        import audit_post_v2_3_reader_pdf_artifact as pdf_audit

        for check, audit, args in ((docx, docx_audit, (docx.DEFAULT_DOCX, docx.LOCAL_RENDER)),
                                   (pdf, pdf_audit, (pdf.DEFAULT_PDF,))):
            with patch.object(check, "observe", side_effect=AssertionError), redirect_stdout(io.StringIO()), \
                    patch.object(sys, "argv", ["check", "--saved-only"]):
                check.main()
            sentinel = self.root / "build" / audit.REVIEW_DIR.name / "contact_sheets/contact-001.png"
            sentinel.parent.mkdir(parents=True)
            sentinel.write_text("preserve prior review")
            with patch.object(audit, "ROOT", self.root), \
                    patch.object(audit, "inspect_pages", side_effect=KeyboardInterrupt), \
                    self.assertRaises(KeyboardInterrupt):
                audit.observe(*args)
            self.assertEqual(sentinel.read_text(), "preserve prior review")
            self.assertFalse((self.root / "build/.book-rehearsal").exists())


@unittest.skipUnless(importlib.util.find_spec("bs4"), "requires declared archived HTML parser")
class HTMLArchive(unittest.TestCase):
    def setUp(self):
        import validate_post_v2_3_reader_html_artifact as html
        self.html = html

    def members(self, *names):
        data = io.BytesIO()
        with warnings.catch_warnings(), zipfile.ZipFile(data, "w") as archive:
            warnings.simplefilter("ignore", UserWarning)
            for name in names:
                archive.writestr(name, b"fixture")
        with zipfile.ZipFile(data) as archive:
            return self.html.archive_members(archive)

    def test_unsafe_members_duplicates_and_oversize(self):
        for names in (("../bad",), ("/bad",), ("a//b",), ("a", "a"), ("a\\b",)):
            with self.subTest(names=names), self.assertRaises(ValueError):
                self.members(*names)
        with patch.object(self.html, "MAX_BYTES", 2), self.assertRaisesRegex(ValueError, "budget"):
            self.members("page")

    def test_optional_site_and_internal_targets(self):
        members = {"index.html": b'<a id="link" href="#link">test</a>'}
        digest = hashlib.sha256(b"index.html\0" + members["index.html"] + b"\0").hexdigest()
        with tempfile.TemporaryDirectory() as tmp, patch.object(self.html, "EXPECTED_PAGES", 1):
            site = Path(tmp).resolve()
            page = site / "index.html"
            page.write_bytes(members["index.html"])
            self.assertEqual(self.html.check_site(members, digest, site), [])
            self.assertEqual(self.html.inspect_links(members), (1, 1, []))
            page.write_text("edited")
            self.assertTrue(self.html.check_site(members, digest, site))
            self.assertTrue(self.html.inspect_links({"index.html": b'<a href="#missing">test</a>'})[2])

    def test_failed_comparison_leaves_receipt_untouched(self):
        with tempfile.TemporaryDirectory() as folder:
            report = Path(folder) / "saved.json"
            report.write_text("original")
            with patch.object(self.html, "REPORT", report), self.assertRaisesRegex(SystemExit, "saved HTML"):
                self.html.main()
            self.assertEqual(report.read_text(), "original")


class ReaderInspectionInstallation(unittest.TestCase):
    def setUp(self):
        import inspect_curated_reader_format_artifacts as inspection
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.inspection = inspection
        self.output = self.root / "build/report.json"
        self.samples = self.root / "build/samples"
        self.enterContext(patch.multiple(inspection, ROOT=self.root, DEFAULT_PDF_SAMPLE_DIR=self.samples))
        self.inputs = self.enterContext(patch.object(inspection, "inputs", return_value={"source": "first"}))
        self.report = {"source_mode": "fixture", "schema_version": "0.1", "artifact_root": "fixture",
                       "formats": {"pdf": "fixture"}, "generated_at_utc": "first"}

        def inspect(root, samples):
            samples.mkdir()
            (samples / "record.txt").write_text("fixture")
            return self.report

        self.enterContext(patch.object(inspection, "inspect", inspect))

    def run_inspection(self, check=False):
        with redirect_stdout(io.StringIO()):
            self.inspection.inspect_artifacts(self.root, None if check else self.output)
        self.assertFalse((self.root / "build/.review-capture").exists())

    def test_check_preserves_samples_and_timestamp_only_repeat_skips_install(self):
        self.run_inspection(True)
        self.assertFalse(self.samples.exists())
        self.run_inspection()
        stamp = self.output.stat().st_ino
        self.report["generated_at_utc"] = "later"
        self.run_inspection()
        self.assertEqual(self.output.stat().st_ino, stamp)
        saved = self.samples / "record.txt"
        saved.write_text("other editor")
        self.run_inspection(True)
        with self.assertRaisesRegex(ValueError, "different samples"):
            self.run_inspection()
        self.assertEqual(saved.read_text(), "other editor")
        self.assertEqual(self.output.stat().st_ino, stamp)

    def test_report_failure_and_source_drift_do_not_leave_samples(self):
        with patch("projection_files.os.replace", side_effect=OSError("interrupted")), self.assertRaises(OSError):
            self.run_inspection()
        self.assertEqual(list(self.output.parent.iterdir()), [])
        self.inputs.side_effect = [{"source": "first"}, {"source": "first"}, {"source": "other"}]
        with self.assertRaisesRegex(ValueError, "artifacts changed"):
            self.run_inspection()
        self.assertEqual(list(self.output.parent.iterdir()), [])

    def test_unrecognized_report_stays_intact(self):
        self.output.parent.mkdir()
        self.output.write_text('{"author": "preserve"}')
        with self.assertRaisesRegex(ValueError, "unrecognized"):
            self.run_inspection()
        self.assertEqual(self.output.read_text(), '{"author": "preserve"}')
        self.assertFalse(self.samples.exists())


class ReaderRenderInstallation(unittest.TestCase):
    def setUp(self):
        import json
        import render_post_v2_3_reader_successor_html as renderer
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.renderer = renderer
        ed = root / "edition"
        (ed / "chapters").mkdir(parents=True)
        self.enterContext(patch.multiple(renderer, ROOT=root, ED=ed, BUILD=root / "build/reader",
                                         ARCH=ed / "artifacts/reader.zip", AM=ed / "html.json"))
        records = []
        (root / "chapters").mkdir()
        chapters = []
        for i in range(54):
            path = ed / "chapters" / f"chapter-{i}.qmd"
            path.write_text(f"<!-- fixture\nchapter_id: {path.stem}\n-->\n\nhello")
            live = root / "chapters" / path.name
            live.write_text("source")
            chapters.append({"id": path.stem, "file": str(live.relative_to(root))})
            records.append({"chapter_id": path.stem, "file": str(path.relative_to(root)),
                            "curated_source_sha256": renderer.digest(path.read_bytes()),
                            "generated_baseline_sha256": renderer.digest(b"hello")})
        structure = json.dumps({"parts": [{"chapters": chapters}]}).encode()
        (root / "book_structure.json").write_bytes(structure)
        manifest = {"edition_id": "asi-stack-curated-reader-v2.0", "status": "reconciled",
                    "selected_initial_format": "canonical_curated_html", "release_state": "not_yet_rendered",
                    "chapter_records": records, "source_snapshot": {"source_tree_sha256": renderer.digest(structure + b"source"*54),
                    "chapter_ids": [r["chapter_id"] for r in records]}}
        (ed / "manifest.json").write_text(json.dumps(manifest))

        def generate(draft, profile, spine):
            (draft / "chapters").mkdir(parents=True)
            (draft / "_quarto.yml").write_text("fixture")
            for row in records:
                (draft / "chapters" / (row["chapter_id"] + ".qmd")).write_text("hello")

        def render(root, cmd, *, work, cwd, timeout):
            site = cwd / "_reader_site"
            (site / "chapters").mkdir(parents=True)
            for row in records:
                (site / "chapters" / (row["chapter_id"] + ".html")).write_text("fixture")
            for i in range(5):
                (site / f"front-{i}.html").write_text("fixture")

        self.enterContext(patch.object(renderer.build_reader_edition, "source_snapshot", return_value={}))
        self.enterContext(patch.object(renderer.build_reader_edition, "generate", generate))
        self.tool = self.enterContext(patch.object(renderer, "capture", side_effect=render))

    def test_stale_live_chapter_stops_before_assembly(self):
        r = self.renderer
        (r.ROOT / "chapters/chapter-2.qmd").write_text("changed")
        with self.assertRaisesRegex(ValueError, "live source"):
            r.render()
        self.tool.assert_not_called()
        self.assertFalse(r.ARCH.exists())

    def test_no_replacement_and_exact_replay(self):
        import json
        r = self.renderer
        with redirect_stdout(io.StringIO()):
            r.render()
        saved = r.ARCH.read_bytes()
        result = json.loads(r.AM.read_text())
        self.assertEqual(result["archive_sha256"], r.digest(saved))
        with zipfile.ZipFile(r.ARCH) as archive:
            self.assertEqual(len(archive.namelist()), 59)
            self.assertEqual(archive.testzip(), None)
        with self.assertRaisesRegex(ValueError, "preserve existing"):
            r.render()
        self.assertEqual(self.tool.call_count, 1)
        self.assertEqual(saved, r.ARCH.read_bytes())
        self.assertFalse((r.ROOT / "build/.book-rehearsal").exists())

    def test_failed_manifest_install_restores_absence(self):
        import build_tested_site_bundle as bundle
        r = self.renderer
        rename = bundle.install_directory_noreplace

        def interrupt(source, target):
            if target == r.AM:
                self.assertTrue(r.ARCH.is_file())
                raise KeyboardInterrupt
            rename(source, target)

        with patch.object(bundle, "install_directory_noreplace", interrupt), self.assertRaises(KeyboardInterrupt):
            r.render()
        self.assertFalse(r.ARCH.exists())
        self.assertFalse(r.AM.exists())
        self.assertEqual(list((r.ROOT / "build").iterdir()), [])

    def test_failed_tool_and_changed_input_stop_installation(self):
        r = self.renderer
        with patch.object(r, "capture", side_effect=RuntimeError("timed_out")), self.assertRaisesRegex(RuntimeError, "timed_out"):
            r.render()
        with patch.object(r.build_reader_edition, "source_snapshot", side_effect=[{}, {}, {"edited": True}]), \
             self.assertRaisesRegex(ValueError, "input drift"):
            r.render()
        self.assertEqual(list((r.ROOT / "build").iterdir()), [])
        self.assertFalse(r.ARCH.exists())
        self.assertFalse(r.AM.exists())
