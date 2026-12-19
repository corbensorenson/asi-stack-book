"""Local custody and failure controls for text-only Reader checks."""

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import signal
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_audio_script as audio
import generated_directory
import validate_reader_audio_script_probe_manifest as probe
import validate_reader_key_figure_html_probe as html
import validate_reader_public_release_manifest as release
import validate_evidence_git_custody as custody


class ReleasePrerequisites(unittest.TestCase):
    def test_release_identity_and_download_links_are_bound(self):
        for key in ("release_url", "tag", "release_commit", "source_content_commit"):
            manifest = release.load(release.MANIFEST)
            manifest[key] = "unrelated"
            with self.subTest(key=key):
                self.assertTrue(release.semantic_errors(manifest))
        manifest = release.load(release.MANIFEST)
        manifest["artifacts"][0]["download_url"] = manifest["artifacts"][1]["download_url"]
        self.assertTrue(release.semantic_errors(manifest))

    def test_source_and_tag_ancestry_cannot_be_skipped(self):
        with patch.object(release, "verify_revision") as pin, \
                patch.object(release.subprocess, "run", side_effect=[
                    release.subprocess.CompletedProcess([], 0),
                    release.subprocess.CompletedProcess([], 1),
                ]) as command, self.assertRaisesRegex(ValueError, "ancestry"):
            release.check_history()
        pin.assert_called_once_with(release.RELEASE, tag=release.TAG, root=release.ROOT)
        for call in command.call_args_list:
            self.assertEqual(call.kwargs["env"]["GIT_ALLOW_PROTOCOL"], "")
            self.assertEqual(call.kwargs["timeout"], 30)

    def test_clean_dirty_and_timed_out_are_distinct(self):
        with patch.object(custody, "git_porcelain", return_value=""), redirect_stdout(io.StringIO()):
            custody.main()
        with patch.object(custody, "git_porcelain", return_value=" M evidence_quality/check.json\n" * 40), \
                self.assertRaisesRegex(SystemExit, "40 uncommitted") as result:
            custody.main()
        self.assertIn("15 more", str(result.exception))
        with patch.object(custody.subprocess, "run", side_effect=custody.subprocess.TimeoutExpired("git", 30)), \
                self.assertRaisesRegex(SystemExit, "Cannot establish"):
            custody.main()


class ReaderScriptWorkspace(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.output = self.root / "build/audio_script"
        self.directory = self.root / "scratch/scripts"
        self.directory.mkdir(parents=True)
        self.manifest = {"requested_source_mode": audio.DEFAULT_SOURCE_MODE,
                         "script_files": ["chapter.md"], "chapter_markers": "markers.md",
                         "pronunciation_glossary": "glossary.md", "proof_equation_reading_rules": "rules.md",
                         "companion_notes": "notes.md", "audio_review_checklist": "checklist.md"}
        (self.directory / "audio_manifest.json").write_text(json.dumps(self.manifest))
        for name in ("chapter", "markers", "glossary", "rules", "notes", "checklist"):
            (self.directory / f"{name}.md").write_text(name)

    def install(self):
        with patch.object(audio, "source_snapshot", return_value={}):
            audio.install_scripts(self.output, self.directory, self.manifest, {})

    def test_preserve_old_review_and_local_edits(self):
        self.output.mkdir(parents=True)
        saved = self.output / "my-notes.md"
        saved.write_text("mine")
        with self.assertRaisesRegex(ValueError, "empty"):
            audio.generate(self.output)
        with self.assertRaisesRegex(ValueError, "legacy"):
            self.install()
        self.assertEqual(saved.read_text(), "mine")
        self.assertEqual(list(self.output.iterdir()), [saved])

    def test_checked_install_noop_replacement_and_failure(self):
        self.install()
        chapter = self.output / "chapter.md"
        initial = chapter.stat().st_mtime_ns
        with patch.object(generated_directory, "exchange_directories", side_effect=AssertionError):
            self.install()
        self.assertEqual(chapter.stat().st_mtime_ns, initial)
        (self.directory / "chapter.md").write_text("revision")
        with patch.object(generated_directory, "sync_stage", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.install()
        self.assertEqual(chapter.read_text(), "chapter")
        self.assertFalse(list(self.output.parent.glob(".*-stage-*")))
        self.install()
        self.assertEqual(chapter.read_text(), "revision")
        chapter.write_text("later edit")
        with self.assertRaisesRegex(ValueError, "integrity"):
            self.install()
        self.assertEqual(chapter.read_text(), "later edit")

    def test_unexpected_or_changed_inputs_do_not_install(self):
        extra = self.directory / "unknown.md"
        extra.write_text("unknown")
        with self.assertRaisesRegex(ValueError, "unexpected"):
            self.install()
        extra.unlink()
        with patch.object(audio, "source_snapshot", return_value={"new": "a" * 64}):
            with self.assertRaisesRegex(ValueError, "inputs changed"):
                audio.install_scripts(self.output, self.directory, self.manifest, {})
        self.assertFalse(self.output.exists())

    def test_private_cleanup_after_signal_and_generation_error(self):
        original = signal.getsignal(signal.SIGTERM)
        with patch.object(audio, "ROOT", self.root), patch.object(audio, "source_snapshot", return_value={}):
            for error in (ValueError("broken generation"), KeyboardInterrupt()):
                with patch.object(audio, "generate", side_effect=error), self.assertRaises(type(error)):
                    with audio.checked_workspace():
                        self.fail("unexpected observation")
                self.assertFalse((self.root / "build/.book-rehearsal").exists())
            with patch.object(audio, "generate", return_value={}), patch.object(audio, "validate_workspace"):
                with self.assertRaises(KeyboardInterrupt):
                    with audio.checked_workspace():
                        signal.raise_signal(signal.SIGTERM)
                self.assertEqual(signal.getsignal(signal.SIGTERM), original)
                self.assertFalse((self.root / "build/.book-rehearsal").exists())

    def test_assets_are_excluded_but_unlisted_pages_are_detectable(self):
        (self.directory / "assets").mkdir()
        (self.directory / "assets/research-studies.qmd").touch()
        page = self.directory / "unexpected.qmd"
        page.touch()
        with patch.object(audio, "load_structure", return_value={"parts": []}):
            self.assertEqual(audio.ordered_reader_qmd_files(self.directory), [page])

    def test_probe_reuses_the_same_checked_script(self):
        tracked = probe.load_json(probe.MANIFEST)
        with patch.object(audio, "ROOT", self.root), patch.object(audio, "source_snapshot", return_value={}), \
                patch.object(audio, "generate", return_value=self.manifest) as generate, \
                patch.object(audio, "validate_workspace") as check, \
                patch.object(probe, "validate_generated_workspace") as observe:
            probe.validate_manifest(tracked)
            generate.assert_called_once()
            check.assert_called_once()
            observe.assert_called_once()
            self.assertIs(check.call_args.args[1], observe.call_args.args[0])
            self.assertEqual(check.call_args.args[0], observe.call_args.args[1])
        self.assertFalse((self.root / "build/.book-rehearsal").exists())


class HistoricalHTMLProbe(unittest.TestCase):
    def test_historical_targets_and_record_are_independent(self):
        with patch.object(html, "build_and_render", side_effect=AssertionError):
            stored = html.current_probe_result(historical=True)
            self.assertEqual(stored["figure_count"], 10)
            manifest = html.load_json(html.MANIFEST)
            manifest["reader_handoff_contract"]["key_figure_targets"][0]["id"] = "unreviewed"
            with patch.object(html, "load_json", return_value=manifest), redirect_stdout(io.StringIO()), \
                    self.assertRaises(SystemExit):
                html.current_probe_result(historical=True)

    def test_frozen_write_refused_before_generation(self):
        with patch.object(sys, "argv", ["check", "--write-result"]), \
                patch.object(html, "active_spine_differs_from_historical_snapshot", return_value=True), \
                patch.object(html, "current_probe_result", side_effect=AssertionError), \
                redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
            html.main()


class FrozenFormatReview(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.edition = self.root / "edition"
        self.edition.mkdir()
        self.result = self.edition / "record.json"
        self.doc = self.root / "report.md"
        self.source = self.root / "source.txt"
        self.source.write_text("fixture")
        (self.edition / "manifest.json").write_text('{"historical_spine_snapshot":{"chapter_ids":["a"]}}')
        (self.root / "book_structure.json").write_text('{"parts":[{"chapters":[{"id":"a"}]}]}')

    def pair(self, **changes):
        from review_capture import review_pair
        args = dict(observe=lambda: {"title": "alpha"}, validate_result=lambda value: [],
                    render_doc=lambda value: value["title"], validate_doc=lambda text, errors: None,
                    sources=lambda: [self.source], write_manifest=True, write_doc=True)
        return review_pair(self.root, self.result, self.doc, **(args | changes))

    def test_saved_review_documents_are_exact_without_reobserving(self):
        import validate_curated_reader_pdf_page_review as pages
        import validate_reader_key_figure_docx_layout as docx
        import validate_reader_key_figure_pdf_layout as pdf
        import validate_reader_key_figure_format_probe as probe
        import validate_reader_key_figure_epub_layout as epub
        import validate_reader_key_figure_raster_probe as raster
        (self.root / "book_structure.json").write_text('{"parts":[{"chapters":[{"id":"different"}]}]}')
        for owner in (pages, docx, pdf, probe, epub, raster):
            capture = "build_observed" if owner is pages else "observe"
            with self.subTest(owner=owner.__name__), patch.object(owner, capture, side_effect=AssertionError), \
                    patch.object(sys, "argv", ["check"]), redirect_stdout(io.StringIO()):
                owner.main()
                with patch.object(sys, "argv", ["check", "--write-manifest"]), \
                        patch.multiple(owner, ROOT=self.root, RESULT=self.result, DOC=self.doc), \
                        self.assertRaisesRegex(ValueError, "selection has changed"):
                    owner.main()

    def test_preserve_manual_text_and_exact_no_op(self):
        self.pair()
        saved = self.result.stat().st_ino, self.doc.stat().st_mtime_ns
        self.pair()
        self.assertEqual(saved, (self.result.stat().st_ino, self.doc.stat().st_mtime_ns))
        self.doc.write_text("author edit")
        with self.assertRaisesRegex(ValueError, "preserve differing"):
            self.pair(write_manifest=False)
        self.assertEqual(self.doc.read_text(), "author edit")
        self.doc.unlink()
        self.pair(write_manifest=False)
        self.assertEqual(self.doc.read_text(), "alpha")
        self.assertEqual(self.result.stat().st_ino, saved[0])

    def test_interruption_removes_only_new_document(self):
        import build_tested_site_bundle as bundle
        rename = bundle.install_directory_noreplace

        def stop(source, destination):
            if destination == self.result:
                self.assertEqual(self.doc.read_text(), "alpha")
                raise KeyboardInterrupt
            rename(source, destination)

        with patch.object(bundle, "install_directory_noreplace", stop), self.assertRaises(KeyboardInterrupt):
            self.pair()
        self.assertFalse(self.doc.exists())
        self.assertFalse(self.result.exists())
        self.assertFalse((self.root / "build/.reader-review-incomplete").exists())

    def test_observation_drift_and_incomplete_set(self):
        def edit():
            self.source.write_text("edited")
            return {"title": "alpha"}
        with self.assertRaisesRegex(ValueError, "inputs changed"):
            self.pair(observe=edit)
        with self.assertRaisesRegex(ValueError, "bad text"):
            self.pair(validate_doc=lambda text, errors: errors.append("bad text"))
        with self.assertRaisesRegex(ValueError, "missing companion"):
            self.pair(write_doc=False)
        (self.root / "build/.reader-review-incomplete").mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "interrupted"):
            self.pair()
        self.assertFalse(self.doc.exists())
        self.assertFalse(self.result.exists())

    def test_flow_validates_before_install_and_reuses_saved_report(self):
        import hashlib
        import validate_curated_reader_pdf_reading_flow as flow
        manifest = json.loads(flow.MANIFEST.read_bytes())
        observed = manifest.pop("pdf_reading_flow_review")
        pdf = self.root / flow.PDF_SOURCE
        pdf.parent.mkdir(parents=True)
        pdf.write_bytes(b"fixture")
        observed["source_sha256"] = hashlib.sha256(pdf.read_bytes()).hexdigest()
        manifest["inspection_summary"]["pdf"]["sha256"] = observed["source_sha256"]
        for key in ("pdf_layout_audit", "pdf_visual_raster_audit", "pdf_viewer_review"):
            manifest[key]["source_sha256"] = observed["source_sha256"]
        self.result.write_text(json.dumps(manifest, indent=2) + "\n")
        report = self.root / flow.REPORT.relative_to(flow.ROOT)
        with patch.multiple(flow, ROOT=self.root, MANIFEST=self.result, REPORT=report), \
                patch.object(flow, "observe", return_value=observed) as read:
            prior = self.result.read_bytes()
            read.return_value = dict(observed, pdfinfo_pages=1)
            with self.assertRaisesRegex(ValueError, "pdfinfo_pages"):
                flow.check_flow(True)
            self.assertFalse(report.exists())
            self.assertEqual(self.result.read_bytes(), prior)
            read.return_value = observed
            flow.check_flow(True)
            saved = self.result.stat().st_ino, report.stat().st_mtime_ns
            flow.check_flow(False)
            flow.check_flow(True)
            self.assertEqual(saved, (self.result.stat().st_ino, report.stat().st_mtime_ns))
            report.write_text("manual")
            with self.assertRaisesRegex(ValueError, "refusing to replace"):
                flow.check_flow(True)
            self.assertEqual(report.read_text(), "manual")

    def test_format_sections_share_artifact_and_manifest_checks(self):
        import hashlib
        from review_capture import format_review
        import validate_curated_reader_format_probe_manifest as validator
        manifest = json.loads(validator.MANIFEST.read_bytes())
        source = self.root / manifest["pdf_layout_audit"]["source_artifact"]
        source.parent.mkdir(parents=True)
        source.write_bytes(b"text fixture")
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        manifest["inspection_summary"]["pdf"]["sha256"] = digest
        for key in ("pdf_layout_audit", "pdf_visual_raster_audit", "pdf_viewer_review", "pdf_reading_flow_review"):
            manifest[key]["source_sha256"] = digest
        key = "pdf_visual_raster_audit"
        recorded = manifest.pop(key)
        self.result.write_text(json.dumps(manifest, indent=2) + "\n")
        prior = self.result.read_bytes()

        def submit(observe):
            return format_review(self.root, self.result, source, key, write=True, observe=observe)

        with self.assertRaisesRegex(ValueError, "pages_rendered"):
            submit(lambda: dict(recorded, pages_rendered=511))
        self.assertEqual(self.result.read_bytes(), prior)
        submit(lambda: recorded)
        accepted = self.result.read_bytes()
        self.assertEqual(json.loads(accepted)[key]["pages_rendered"], 513)
        with self.assertRaisesRegex(ValueError, "preserve"):
            submit(lambda: dict(recorded, review_boundary="replacement"))

        def edit():
            source.write_text("changed")
            return recorded

        with self.assertRaisesRegex(ValueError, "input changed"):
            submit(edit)
        with self.assertRaisesRegex(ValueError, "artifact differs"):
            submit(lambda: self.fail("must stop before capture"))
        self.assertEqual(self.result.read_bytes(), accepted)


class ReaderAmendment(unittest.TestCase):
    def setUp(self):
        import build_post_v2_3_reader_v2_1 as owner
        self.owner = owner
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.out = self.root / owner.OUT.relative_to(owner.ROOT)
        self.manifest = self.out / "manifest.json"
        self.structure = self.root / "book_structure.json"
        self.predecessor = self.root / owner.PREDECESSOR.relative_to(owner.ROOT)
        self.enterContext(patch.multiple(owner, ROOT=self.root, STRUCTURE=self.structure,
                                         PREDECESSOR=self.predecessor, OUT=self.out))

    def test_divergent_selection_refuses_before_assembly(self):
        with patch.object(self.owner, "_build_into", side_effect=AssertionError), \
                patch.object(self.owner, "reference", return_value=({}, {self.manifest: b'{"source_snapshot":{"book_structure_sha256":"old"}}'})), \
                self.assertRaisesRegex(ValueError, "original 54"):
            self.owner.verify(saved=False, write=True)
        self.assertFalse(self.out.exists())
        self.assertFalse((self.root / "build").exists())

    def test_interrupted_restore_preserves_prior_and_retries_only_missing(self):
        from contextlib import contextmanager
        import hashlib
        import build_tested_site_bundle as bundle

        owner = self.owner
        live = self.root / "chapters/example.qmd"
        live.parent.mkdir()
        live.write_text("example")
        self.predecessor.parent.mkdir(parents=True)
        self.predecessor.write_text('{"edition_id":"v2"}')
        structure = {"parts": [{"chapters": [{"id": "example", "title": "Example", "file": "chapters/example.qmd"}]}]}
        self.structure.write_text(json.dumps(structure))
        generated = self.root / "generated"
        (generated / "chapters").mkdir(parents=True)
        (generated / "chapters/example.qmd").write_text("generated chapter")

        @contextmanager
        def prepared(*args, **kwargs):
            yield generated, {}, {}, lambda: None

        self.enterContext(patch.object(owner.build_reader_edition, "checked_workspace", prepared))
        sample = self.root / "expected"
        owner._build_into(sample, structure, "a"*40)
        expected = {self.out / p.relative_to(sample): p.read_bytes() for p in sample.rglob("*") if p.is_file()}
        self.enterContext(patch.object(owner, "reference", return_value=(structure, expected)))
        self.out.mkdir()
        existing = self.out / "README.md"
        existing.write_bytes(expected[existing])
        prior = existing.stat().st_ino
        chapter = self.out / "chapters/example.qmd"
        rename = bundle.install_directory_noreplace

        def interrupt(source, destination):
            if destination == self.manifest:
                self.assertTrue(chapter.exists())
                raise KeyboardInterrupt
            rename(source, destination)

        with patch.object(bundle, "install_directory_noreplace", interrupt), self.assertRaises(KeyboardInterrupt):
            owner.verify(saved=False, write=True)
        self.assertFalse(chapter.exists())
        self.assertFalse(self.manifest.exists())
        self.assertEqual(list((self.root / "build").iterdir()), [])
        with redirect_stdout(io.StringIO()):
            owner.verify(saved=False, write=True)
            before = {p: (p.stat().st_ino, p.stat().st_mtime_ns) for p in expected}
            with patch.object(owner, "_build_into", side_effect=AssertionError):
                owner.verify(saved=False, write=True)
        self.assertEqual(before, {p: (p.stat().st_ino, p.stat().st_mtime_ns) for p in expected})
        self.assertEqual(prior, existing.stat().st_ino)
        self.assertEqual(hashlib.sha256(chapter.read_bytes()).hexdigest(), owner.sha(generated / "chapters/example.qmd"))
        chapter.write_text("later edit")
        with self.assertRaisesRegex(ValueError, "changed v2.1"):
            owner.verify(saved=False, write=True)
        self.assertEqual(chapter.read_text(), "later edit")

    def test_changed_or_unexpected_entries_never_disappear(self):
        self.out.mkdir(parents=True)
        self.manifest.write_text("manual")
        with self.assertRaisesRegex(ValueError, "changed v2.1"):
            self.owner.check_tree(self.out, {self.manifest: b"candidate"}, allow_missing=True)
        extra = self.out / "retained"
        extra.symlink_to(self.structure)
        with self.assertRaisesRegex(ValueError, "unexpected"):
            self.owner.check_tree(self.out, {self.manifest: b"manual"}, allow_missing=True)
        self.assertTrue(extra.is_symlink())
        self.assertEqual(self.manifest.read_text(), "manual")
