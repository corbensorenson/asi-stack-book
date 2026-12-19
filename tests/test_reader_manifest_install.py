"""Exercise manifest-last installation with disposable text and real file swaps."""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import signal
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_tested_site_bundle as bundle
import sync_visual_edition_embeds as embeds
from projection_files import install_text_set


class ManifestInstallation(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.enterContext(redirect_stderr(io.StringIO()))
        self.root = Path(scratch.name).resolve()
        self.stage = self.root / "build/.test-incomplete"
        self.record = self.root / "manifest.json"
        self.link = self.root / "generated/crosswalk.json"
        self.link.parent.mkdir()
        self.outputs = {self.record: "new manifest", self.link: "new link"}
        for path in self.outputs:
            path.write_text("old")
        self.original = self.snapshot()

    def snapshot(self):
        return {path: (path.read_bytes(), path.stat().st_ino, path.stat().st_mtime_ns)
                for path in self.outputs if path.exists()}

    def install(self, rebuild=None):
        return install_text_set(self.root, self.stage, self.record, self.outputs,
                                rebuild or (lambda: self.outputs.copy()))

    def test_stale_embed_waits_for_valid_index_and_preserves_authored_text(self):
        index = self.root / "index.qmd"
        chapter = self.root / "chapters/x.qmd"
        chapter.parent.mkdir()
        source = "---\ntitle: Test\n---\n\n# Body\n"
        block = (embeds.BEGIN.format(chapter_id="x") + "\nGenerated\n"
                 + embeds.END.format(chapter_id="x"))
        projected = embeds.insert_after_front_matter(source, block)
        chapter.write_text(projected)
        index.write_text("Missing marker\n")
        preview = self.root / "preview.json"
        preview.write_text('{"entries":[]}')
        (self.root / "x.json").write_text('{"chapter_id":"x","lifecycle_state":"stale"}')
        (self.root / "book_structure.json").write_text(json.dumps(
            {"parts": [{"chapters": [{"id": "x", "file": "chapters/x.qmd"}]}]}))
        self.record.write_text(json.dumps({
            "chapters": [{"chapter_id": "x", "chapter_path": "chapters/x.qmd", "packet_path": "x.json"}],
            "counts": {"youtube_videos_published": 0, "current_quarto_embeds": 0}}))
        with patch.multiple(embeds, ROOT=self.root, MANIFEST=self.record, INDEX=index,
                            PREVIEW_BINDINGS=preview), patch.object(sys, "argv", ["tool", "--write"]), \
                redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(SystemExit, "insertion point"):
                embeds.main()
            self.assertEqual(chapter.read_text(), projected)
            self.assertEqual(index.read_text(), "Missing marker\n")
            index.write_text("## Intro {#60-second-trust-surface}\n")
            embeds.main()
            self.assertEqual(chapter.read_text(), source)
            self.assertIn(embeds.ROSTER_BEGIN, index.read_text())
            saved = [p.stat().st_ino for p in (index, chapter)]
            embeds.main()
            self.assertEqual(saved, [p.stat().st_ino for p in (index, chapter)])
            self.assertFalse((self.root / "build/.visual-embeds-incomplete").exists())

    def test_transcript_drops_the_input_on_truncated_conversion(self):
        transcript = self.root / "source.md"
        transcript.write_text("## Example")
        with patch.object(embeds, "ROOT", self.root), patch.object(
                embeds, "execute_guarded", return_value={"status": "passed", "log_truncated": True}) as run:
            with self.assertRaisesRegex(ValueError, "truncated output"):
                embeds.transcript_body(transcript)
            self.assertFalse((run.call_args.kwargs["cwd"] / "input.md").exists())
            self.assertEqual(transcript.read_text(), "## Example")

    def test_publishes_manifest_last_and_skips_repeat(self):
        exchange = bundle.exchange_directories
        with patch.object(bundle, "exchange_directories", wraps=exchange) as swaps:
            self.assertEqual(self.install(), 2)
            self.assertEqual([call.args[1] for call in swaps.call_args_list], [self.link, self.record])
            saved = self.snapshot()
            self.assertEqual(self.install(), 0)
            self.assertEqual(self.snapshot(), saved)
            self.assertEqual(swaps.call_count, 2)
        self.assertFalse(self.stage.exists())

    def test_failed_last_swap_rolls_back_earlier_writes_and_additions(self):
        fresh = self.root / "generated/new"
        self.outputs[fresh] = "new"
        exchange = bundle.exchange_directories

        def fail(candidate, path):
            if path == self.record:
                self.assertTrue(fresh.exists())
                raise OSError("simulated failure")
            exchange(candidate, path)

        with patch.object(bundle, "exchange_directories", side_effect=fail), self.assertRaises(OSError):
            self.install()
        self.assertEqual(self.snapshot(), self.original)
        self.assertFalse(self.stage.exists())

    def test_signal_after_exchange_before_return_restores_original_inode(self):
        exchange = bundle.exchange_directories
        def interrupt(candidate, path):
            exchange(candidate, path)
            if path == self.record and path.read_text() == "new manifest":
                signal.raise_signal(signal.SIGTERM)

        with patch.object(bundle, "exchange_directories", side_effect=interrupt), self.assertRaises(KeyboardInterrupt):
            self.install()
        self.assertEqual(self.snapshot(), self.original)
        self.assertFalse(self.stage.exists())

    def test_source_change_before_and_after_install(self):
        for change in (1, 2):
            calls = []
            def rebuild():
                calls.append(1)
                return {} if len(calls) == change else self.outputs
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.install(rebuild)
            self.assertEqual(self.snapshot(), self.original)
            self.assertFalse(self.stage.exists())

    def test_concurrent_edit_after_swap_preserves_both_versions_and_journal(self):
        def rebuild():
            if self.record.read_text() == "new manifest":
                self.link.write_text("manual change")
            return self.outputs

        with self.assertRaisesRegex(ValueError, "concurrent change"):
            self.install(rebuild)
        self.assertEqual(self.link.read_text(), "manual change")
        journal = json.loads((self.stage / "staging.json").read_bytes())
        self.assertEqual(journal["state"], "incomplete")
        self.assertEqual((self.stage / journal["files"][0]["slot"]).read_text(), "old")
        with self.assertRaisesRegex(ValueError, "interrupted"):
            self.install()

    def test_manifest_conflict_does_not_prevent_earlier_restores(self):
        def rebuild():
            if self.record.read_text() == "new manifest":
                self.record.write_text("edited")
            return self.outputs

        with self.assertRaisesRegex(ValueError, "concurrent change"):
            self.install(rebuild)
        self.assertEqual(self.snapshot()[self.link], self.original[self.link])
        self.assertEqual(self.record.read_text(), "edited")
        journal = json.loads((self.stage / "staging.json").read_bytes())
        self.assertEqual((self.stage / journal["files"][-1]["slot"]).read_text(), "old")

    def test_over_budget_and_wrong_destinations_never_replace(self):
        for path, text in ((self.root / "huge", "a" * (16 * 1024 * 1024)),
                           (self.root / "../escape", "a"), (self.root / "build/alias", "a")):
            with self.subTest(path=path), self.assertRaises(ValueError):
                self.outputs[path] = text
                self.install()
            del self.outputs[path]
        link = self.root / "link"
        link.symlink_to(self.record)
        self.outputs[link] = "overwrite"
        with self.assertRaises(ValueError):
            self.install()
        self.assertEqual(self.record.read_text(), "old")
        self.assertFalse(self.stage.exists())
