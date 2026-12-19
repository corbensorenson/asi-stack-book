"""Offline refusal and recovery controls for historical records and Reader drafts."""

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_final_release_rights_routing as routing
import build_resource_ci_cost_profile as costs
import build_tested_site_bundle as bundle
from generated_directory import desired_receipt
import init_curated_reader_chapter as starter
import repository_custody as history
import validate_reader_manuscript_manifest as reader


class FrozenRecords(unittest.TestCase):
    def test_inheritance_does_not_load_current_chapter_data(self):
        import build_p7_1a_w3_inheritance_guard as guard
        with patch.object(guard, "load", side_effect=AssertionError("live read")):
            self.assertEqual(json.loads(guard.ARTIFACT.read_bytes()), guard.build())

    def test_shared_navigation_does_not_hide_shared_argument(self):
        import build_p7_1a_w3_inheritance_guard as guard
        sample = next(match.group() for p in sorted((ROOT / "chapters").glob("*.qmd"))
                      if (match := guard.LAB_INSTRUCTIONS.search(p.read_text())))
        ui = sample + "\n\n" + guard.LIFECYCLE_LINK
        self.assertFalse(guard.without_navigation(ui).strip())
        body = ui + "\n\nA system with a perfect log of the wrong source can still fail this test."
        copies = {str(i): guard.without_navigation(body) for i in range(guard.MINIMUM_SPREAD)}
        self.assertGreater(guard.ngram_metric(copies, True)["distinct_repeated_12_grams"], 0)

    def test_reader_review_binds_both_versions(self):
        import reader_integration_review as integration
        for path, (before, after) in integration.SUCCESSORS.items():
            self.assertTrue(integration.matches(path, before, after))
            self.assertFalse(integration.matches(path, after, after))
            self.assertFalse(integration.matches(path, before, "0" * 64))


    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.path = self.root / "results/receipt.json"
        self.saved = b'{"decision": "original"}\n'
        self.rev = "a" * 40
        self.enterContext(patch.object(history, "historical_files", return_value={"results/receipt.json": self.saved}))

    def restore(self, **options):
        return history.reviewed_record(self.root, self.path, self.rev, restore=True, **options)

    def test_restore_missing_and_preserve_edits(self):
        with self.assertRaisesRegex(ValueError, "differs"):
            self.restore(regenerate=lambda: b"other decision")
        self.assertFalse(self.path.exists())
        self.restore()
        identity = self.path.stat()
        self.restore()
        self.assertEqual(self.path.stat().st_ino, identity.st_ino)
        self.assertEqual(self.path.stat().st_mtime_ns, identity.st_mtime_ns)
        self.path.write_bytes(b"local change")
        with self.assertRaisesRegex(ValueError, "changed"):
            self.restore()
        self.assertEqual(self.path.read_bytes(), b"local change")

    def test_late_drift_and_uncertain_recovery(self):
        outcomes = iter([self.saved, self.saved, b"other"])
        with self.assertRaisesRegex(ValueError, "differs"):
            self.restore(regenerate=lambda: next(outcomes))
        self.assertFalse(self.path.exists())
        stage = self.root / "build/.record-restore-incomplete"
        stage.mkdir()
        with self.assertRaisesRegex(ValueError, "interrupted"):
            self.restore()
        self.assertTrue(stage.is_dir())

    def test_routing_needs_the_pinned_tag_and_full_tree(self):
        for head in (b"", b"1"*40):
            with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, head)) as git, \
                    self.assertRaisesRegex(ValueError, "must resolve"):
                routing.exact_release_paths()
            self.assertEqual(git.call_count, 1)
            self.assertEqual(git.call_args.kwargs["env"]["GIT_ALLOW_PROTOCOL"], "")
            self.assertEqual(git.call_args.kwargs["timeout"], 30)
        with patch.object(routing, "verify_revision", return_value=routing.REVISION), \
                patch.object(subprocess, "check_output", return_value=b"one\0") as tree, \
                self.assertRaisesRegex(ValueError, "incomplete"):
            routing.exact_release_paths()
        self.assertEqual(tree.call_args.args[0][-1], routing.REVISION)
        self.assertEqual(tree.call_args.kwargs["timeout"], 30)
        self.assertEqual(tree.call_args.kwargs["env"]["GIT_NO_LAZY_FETCH"], "1")

    def test_profile_restore_never_invokes_live_capture(self):
        with patch.object(costs, "build_record", side_effect=AssertionError), \
                patch.object(costs, "checked_result", return_value={"runs": []}) as check, \
                patch.object(sys, "argv", ["profile", "--write-result"]), redirect_stdout(io.StringIO()):
            costs.main()
        check.assert_called_once_with(restore=True)

    def test_live_preview_failure_is_not_a_record(self):
        with patch.object(costs, "RESULT", self.path), \
                patch("review_capture.capture", side_effect=RuntimeError("timed_out")) as run, \
                patch.object(sys, "argv", ["profile"]), self.assertRaisesRegex(SystemExit, "timed_out"):
            costs.main()
        self.assertFalse(self.path.exists())
        self.assertEqual(run.call_args.kwargs["timeout"], 90)
        self.assertEqual(run.call_args.kwargs["env"]["GH_PROMPT_DISABLED"], "1")


class ReaderStarter(unittest.TestCase):
    def setUp(self):
        self.root = root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(redirect_stdout(io.StringIO()))
        self.live = root / "chapters/example.qmd"
        self.live.parent.mkdir()
        self.live.write_text("live")
        self.structure = root / "book_structure.json"
        chapter = {"id": "example", "file": "chapters/example.qmd", "title": "An Example"}
        self.structure.write_text(json.dumps({"parts": [{"chapters": [chapter]}]}))
        generated = root / "build/reader_edition"
        self.baseline = generated / "chapters/example.qmd"
        self.baseline.parent.mkdir(parents=True)
        self.baseline.write_text("# An Example\n## Minimum Viable Implementation\n## Mature Research Target\n")
        self.receipt = generated / starter.RECEIPT
        self.sign()
        self.manifest = root / "editions/reader_manuscript/v1_0/manifest.json"
        self.target = self.manifest.parent / "chapters/example.qmd"
        self.target.parent.mkdir(parents=True)
        for name in ["editions/reader_manuscript/v1_0/curation_contract.json", "docs/curated_reader_source_contract.md"]:
            (root / name).parent.mkdir(exist_ok=True, parents=True)
            shutil.copyfile(ROOT / name, root / name)
        data = json.loads(starter.MANIFEST.read_bytes())
        data.update(edition_scope="active_reader_draft", historical_spine_snapshot=None,
                    status="not_graduated", chapter_records=[])
        self.manifest.write_text(json.dumps(data))
        self.enterContext(patch.multiple(starter, ROOT=root, STRUCTURE=self.structure, MANIFEST=self.manifest,
                                         CURATED_DIR=self.target.parent, GENERATED_DIR=generated))
        self.enterContext(patch.multiple(reader, ROOT=root, MANIFEST=self.manifest))
        self.enterContext(patch.object(starter, "source_snapshot", return_value={}))
        self.enterContext(patch.object(starter, "git_head", return_value="a"*40))
        self.enterContext(patch.object(starter, "historical_files", return_value={"chapters/example.qmd": b"live"}))

    def sign(self):
        result = desired_receipt("reader_edition", {"chapters/example.qmd": self.baseline.read_bytes()}, {})
        self.receipt.write_text(json.dumps(result))

    def start(self, write=True, force=False):
        starter.initialize("example", write=write, force=force)

    def test_exact_repeat_and_edited_draft(self):
        prior = self.manifest.read_bytes()
        self.start(write=False)
        self.assertFalse(self.target.exists())
        self.assertEqual(prior, self.manifest.read_bytes())
        self.start()
        self.assertIn("Curated reader manuscript draft", self.target.read_text())
        saved = (self.manifest.stat().st_mtime_ns, self.target.stat().st_ino)
        self.start(force=True)
        self.assertEqual(saved, (self.manifest.stat().st_mtime_ns, self.target.stat().st_ino))
        self.target.write_text("author edit")
        with self.assertRaisesRegex(ValueError, "authored"):
            self.start(force=True)
        self.assertEqual(self.target.read_text(), "author edit")

    def test_reject_stale_baseline_and_invalid_headings_without_partial_write(self):
        prior = self.manifest.read_bytes()
        self.baseline.write_text("missing headings")
        with self.assertRaisesRegex(ValueError, "baseline"):
            self.start()
        self.sign()
        with self.assertRaisesRegex(ValueError, "Minimum Viable"):
            self.start()
        self.assertFalse(self.target.exists())
        self.assertEqual(self.manifest.read_bytes(), prior)

    def test_force_cannot_change_historical_snapshot(self):
        self.manifest.write_text('{"edition_scope":"historical_release_snapshot","status":"drafting"}')
        with patch.object(starter, "git_head", side_effect=AssertionError), self.assertRaisesRegex(ValueError, "active draft"):
            self.start(force=True)

    def test_manifest_last_rollback(self):
        before = self.manifest.read_bytes()
        def stop(source, target):
            self.assertEqual(target, self.manifest)
            self.assertTrue(self.target.exists())
            raise KeyboardInterrupt
        with patch.object(bundle, "exchange_directories", side_effect=stop), self.assertRaises(KeyboardInterrupt):
            self.start()
        self.assertEqual(before, self.manifest.read_bytes())
        self.assertFalse(self.target.exists())
        self.assertFalse((self.root / "build/.curated-starter-incomplete").exists())


class TextPackageRepair(unittest.TestCase):
    def setUp(self):
        import repair_curated_reader_docx_links as docx
        import repair_curated_reader_epub_links as epub
        self.epub, self.docx = epub, docx
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(redirect_stdout(io.StringIO()))
        for module in (epub, docx):
            self.enterContext(patch.object(module, "ROOT", self.root))
        self.build = self.root / "build"
        self.build.mkdir()
        self.word = self.build / "sample.docx"
        self.book = self.build / "sample.epub"

    def make_word(self):
        from zipfile import ZipFile
        with ZipFile(self.word, "w") as z:
            z.writestr("word/document.xml", '<w:document xmlns:w="word" xmlns:r="rel"><w:hyperlink r:id="s1"><w:t>Visible text</w:t></w:hyperlink></w:document>')
            z.writestr("word/_rels/document.xml.rels", '<Relationships><Relationship Id="s1" Target="H_external_sources.qmd"/></Relationships>')
            z.writestr("notes.txt", "keep")
            z.comment = b"keep this too"

    def make_book(self, *, target="external-sources-by-other-authors"):
        from zipfile import ZipFile
        with ZipFile(self.book, "w") as z:
            z.writestr("mimetype", "application/epub+zip")
            z.writestr("EPUB/text/ch048.xhtml", '<html><p><figure class></p><a href="H_external_sources.qmd">See H</a><p></figure></p></html>')
            z.writestr("EPUB/text/ch049.xhtml", f'<html id="{target}"/>')
            z.writestr("EPUB/styles/stylesheet1.css", "body {}")
            z.writestr("notes.txt", "keep")

    def test_preview_repair_and_repeat(self):
        from zipfile import ZipFile
        self.make_word()
        self.make_book()
        for path, repair in ((self.word, self.docx.repair_docx), (self.book, self.epub.repair_epub)):
            before = path.read_bytes()
            repair(path, check=True)
            self.assertEqual(path.read_bytes(), before)
            repair(path)
            self.assertNotEqual(path.read_bytes(), before)
            after = path.stat()
            repair(path)
            self.assertEqual(after.st_ino, path.stat().st_ino)
            self.assertEqual(after.st_mtime_ns, path.stat().st_mtime_ns)
            with ZipFile(path) as z:
                self.assertEqual(z.read("notes.txt"), b"keep")
                if path == self.word:
                    self.assertEqual(z.comment, b"keep this too")
                    self.assertIn(b"Visible text", z.read("word/document.xml"))
                    self.assertNotIn(b"hyperlink", z.read("word/document.xml"))
                else:
                    self.assertIn(b"ch049.xhtml#external-sources", z.read("EPUB/text/ch048.xhtml"))
        self.assertEqual(set(self.build.iterdir()), {self.book, self.word})

    def test_missing_epub_anchor_and_non_build_output_refused(self):
        self.make_book(target="wrong-id")
        before = self.book.read_bytes()
        with self.assertRaises(SystemExit):
            self.epub.repair_epub(self.book)
        self.assertEqual(before, self.book.read_bytes())
        with self.assertRaisesRegex(ValueError, "below build"):
            self.epub.repair_epub(self.root / "release.epub")

    def test_corruption_and_late_edits(self):
        import review_capture
        self.make_word()
        original = self.word.read_bytes()
        replace = review_capture.replace_bytes

        def corrupt(path, data, *, check_stage):
            replace(path, data[:-2], check_stage=check_stage)

        with patch.object(review_capture, "replace_bytes", corrupt), self.assertRaisesRegex(ValueError, "staged"):
            self.docx.repair_docx(self.word)
        self.assertEqual(self.word.read_bytes(), original)

        def edit(path, data, *, check_stage):
            path.write_text("manual edit")
            replace(path, data, check_stage=check_stage)

        with patch.object(review_capture, "replace_bytes", edit), self.assertRaisesRegex(ValueError, "changed"):
            self.docx.repair_docx(self.word)
        self.assertEqual(self.word.read_text(), "manual edit")
        self.assertEqual(list(self.build.iterdir()), [self.word])

    def test_different_reviewed_digest_stops_replacement(self):
        import hashlib
        self.make_word()
        original = self.word.read_bytes()
        record = self.root / "editions/reader_manuscript/v1_0/curated_format_probe_manifest.json"
        record.parent.mkdir(parents=True)
        record.write_text(json.dumps({"inspection_summary": {"docx": {"sha256": hashlib.sha256(original).hexdigest()}},
                                     "docx_content_audit": {"source_sha256": "a"*64}}))
        with patch.object(self.docx, "DEFAULT_DOCX", self.word), self.assertRaisesRegex(ValueError, "reviewed package"):
            self.docx.repair_docx(self.word)
        self.assertEqual(self.word.read_bytes(), original)

    def test_unexpected_members_and_interrupted_installation(self):
        from zipfile import ZipFile
        self.make_word()
        with ZipFile(self.word, "a") as z:
            z.writestr("../outside", "no")
        with self.assertRaisesRegex(ValueError, "unexpected"):
            self.docx.repair_docx(self.word)
        self.make_word()
        stage = self.build / ".sample.docx.abcd.incomplete"
        stage.write_text("earlier work")
        with self.assertRaisesRegex(ValueError, "interrupted"):
            self.docx.repair_docx(self.word)
        self.assertEqual(stage.read_text(), "earlier work")


class ReviewBoundaries(unittest.TestCase):
    def test_august_replay_checks_saved_bytes_and_requires_both_revisions(self):
        import reconcile_p7_1c_reader_prose_claim_reviews as replay

        with self.assertRaisesRegex(ValueError, "differs"):
            replay.require_original(replay.OUT, {"count": False}, b'{\n  "count": 0\n}\n')
        with patch.object(replay, "historical_files", side_effect=ValueError("missing revision")) as git:
            with self.assertRaisesRegex(ValueError, "missing revision"):
                replay.main()
            self.assertEqual(replay.ORIGINAL, git.call_args.args[0])

    def setUp(self):
        import sync_manim_v2_production_ledger as ledger

        self.ledger = ledger
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.path = root / "ledger.json"
        self.prior = b'{"entries":[{"chapter_id":"fixture","target":{"stage":"planned"}}]}\n'
        self.path.write_bytes(self.prior)
        self.enterContext(patch.multiple(ledger, ROOT=root, OUTPUT=self.path))
        self.proposed = json.loads(self.prior)
        self.builder = self.enterContext(patch.object(ledger, "build", return_value=self.proposed))

    def preview(self):
        with redirect_stdout(io.StringIO()) as stream:
            self.ledger.sync(preview=True)
        self.assertEqual(self.prior, self.path.read_bytes())
        return stream.getvalue().splitlines()[-1].split()[-1]

    def test_check_is_read_only_and_install_is_bound_to_both_inputs(self):
        with self.assertRaisesRegex(ValueError, "preview"):
            self.ledger.sync()
        change = self.preview()
        self.path.write_bytes(self.prior + b' ')
        with self.assertRaisesRegex(ValueError, "reviewed comparison"):
            self.ledger.sync(reviewed=change)
        self.assertEqual(self.path.read_bytes(), self.prior + b' ')
        self.path.write_bytes(self.prior)
        self.builder.side_effect = [self.proposed, {"entries": []}]
        with self.assertRaisesRegex(ValueError, "inputs changed"):
            self.ledger.sync(reviewed=change)
        self.assertEqual(self.path.read_bytes(), self.prior)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_preserve_targets_and_refuse_missing_ledger(self):
        self.proposed["entries"].clear()
        with self.assertRaisesRegex(ValueError, "discard"):
            self.ledger.sync(reviewed=self.preview())
        self.assertEqual(self.path.read_bytes(), self.prior)
        self.path.unlink()
        with self.assertRaisesRegex(ValueError, "Restore"):
            self.ledger.sync(preview=True)

    def test_install_once_and_leave_identical_copy(self):
        change = self.preview()
        self.ledger.sync(reviewed=change)
        self.assertEqual(json.loads(self.path.read_bytes()), self.proposed)
        before = self.path.stat()
        self.ledger.sync(reviewed=change)
        self.assertEqual(self.path.stat().st_ino, before.st_ino)
        self.assertEqual(self.path.stat().st_mtime_ns, before.st_mtime_ns)


class ProofHandoff(unittest.TestCase):
    def setUp(self):
        import build_p6_9_proof_evidence_handoff as handoff

        self.handoff = handoff
        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.report, self.record = root / "report.md", root / "handoff.json"
        self.report.write_text("prior report")
        self.record.write_text("prior record")
        self.expected = handoff.OUTPUT.read_bytes()
        self.value = json.loads(self.expected)
        self.enterContext(patch.multiple(handoff, ROOT=root, OUTPUT=self.record, REPORT=self.report))
        self.enterContext(patch.object(handoff, "build", return_value=self.value))

    def test_interruption_before_record_restores_report(self):
        swap = bundle.exchange_directories

        def stop(candidate, path):
            if path == self.record:
                self.assertEqual(self.report.read_text(), self.handoff.render_report(self.value))
                raise KeyboardInterrupt
            swap(candidate, path)

        with patch.object(bundle, "exchange_directories", side_effect=stop), self.assertRaises(KeyboardInterrupt):
            self.handoff.main()
        self.assertEqual(self.report.read_text(), "prior report")
        self.assertEqual(self.record.read_text(), "prior record")
        self.assertFalse(self.handoff.checked_stage(self.handoff.ROOT).exists())

    def test_invalid_candidate_and_pending_stage_block_installation(self):
        self.value["source_contract"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "digest binding"):
            self.handoff.main()
        self.handoff.checked_stage(self.handoff.ROOT).mkdir(parents=True)
        with self.assertRaisesRegex(ValueError, "interrupted"):
            self.handoff.main()
        self.assertEqual(self.report.read_text(), "prior report")
        self.assertEqual(self.record.read_text(), "prior record")
