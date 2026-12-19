"""Disposable text fixtures for Reader installation and supervised format checks."""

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
import build_reader_edition as reader
import generated_directory as generated
import render_reader_formats as formats


class ReaderInstall(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.output = self.root / "reader"
        self.work = self.root / "build/.book-rehearsal"
        for module in (formats, reader):
            self.enterContext(patch.object(module, "ROOT", self.root))
        self.enterContext(redirect_stdout(io.StringIO()))
        self.enterContext(patch.object(reader, "validate_workspace"))
        self.snapshot = self.enterContext(patch.object(reader, "source_snapshot", return_value={}))
        self.generator = self.enterContext(patch.object(reader, "generate", side_effect=self.generate))

    @staticmethod
    def generate(directory, profile, spine):
        directory.mkdir()
        summary = {"output_dir": str(directory), "chapters": 1, "formats": ["html"]}
        (directory / "reader_manifest.json").write_text(json.dumps(summary))
        (directory / "chapter.qmd").write_text(profile)
        return summary

    def build(self, profile="reader_release"):
        with reader.checked_workspace(profile) as args:
            reader.install_workspace(self.output, *args)

    def test_noop_then_complete_replacement(self):
        self.build()
        chapter = self.output / "chapter.qmd"
        manifest = json.loads((self.output / "reader_manifest.json").read_bytes())
        self.assertEqual(manifest["output_dir"], str(self.output))
        with patch.object(generated, "exchange_directories", side_effect=AssertionError):
            self.build()
        self.generator.side_effect = lambda folder, profile, spine: self.generate(folder, "updated", spine)
        self.build()
        self.assertEqual(chapter.read_text(), "updated")
        self.assertFalse(self.work.exists())

    def test_unowned_link_edited_and_overlapping_destinations(self):
        self.output.mkdir()
        (self.output / "mine").write_text("keep")
        link = self.root / "link"
        link.symlink_to(self.output)
        for output in (self.output, link, self.work / "child", self.root / "assets/new"):
            with self.subTest(output=output), self.assertRaises(ValueError):
                reader.check_destination(output)
        self.assertEqual((self.output / "mine").read_text(), "keep")
        self.output = self.root / "fresh"
        self.build()
        chapter = self.output / "chapter.qmd"
        chapter.write_text("my edit")
        with self.assertRaisesRegex(ValueError, "integrity"):
            self.build()
        self.assertEqual(chapter.read_text(), "my edit")

    def test_late_input_change_and_interruption(self):
        self.build()
        original = self.output.stat().st_ino
        self.snapshot.side_effect = [{}, {}, {"chapter": "0" * 64}]
        with self.assertRaisesRegex(ValueError, "inputs changed"):
            self.build()
        self.snapshot.side_effect = None
        self.generator.side_effect = lambda *args: signal.raise_signal(signal.SIGTERM)
        with self.assertRaises(KeyboardInterrupt):
            self.build()
        self.assertEqual(self.output.stat().st_ino, original)
        self.assertFalse(self.work.exists())

    def render(self, *formats_requested):
        with patch.object(sys, "argv", ["render", "--output", str(self.output), "--formats", *formats_requested]), \
                patch.object(formats.shutil, "which", return_value="/fixture"):
            formats.main()

    @staticmethod
    def simulate(command, *, cwd, log, **kwargs):
        assert not (cwd / "format_artifacts").exists()
        assert kwargs["max_log_bytes"] == 4 * 1024 * 1024
        assert kwargs["timeout"] in (900, 1800)
        kwargs["check_resources"]()
        site = cwd / "_reader_site"
        site.mkdir()
        log.write_text("diagnostic")
        if command[-1] == "html":
            (site / "index.html").write_text("fixture")
            (site / "style.css").write_text("fixture")
        return {"status": "passed", "exit_code": 0, "log_truncated": False}

    def test_missing_second_format_preserves_output_and_diagnostics(self):
        self.build()
        before = self.output.stat().st_ino
        with patch.object(formats, "execute_guarded", side_effect=self.simulate), \
                self.assertRaisesRegex(SystemExit, "preserved"):
            self.render("html", "docx")
        self.assertEqual(before, self.output.stat().st_ino)
        self.assertFalse((self.output / "format_artifacts").exists())
        self.assertFalse(self.work.exists())
        self.assertEqual([p.read_text() for p in self.root.rglob("*.log")], ["diagnostic"])

    def test_cancellation_stops_remaining_formats(self):
        def cancel(*args, **kwargs):
            result = self.simulate(*args, **kwargs)
            return dict(result, status="cancelled", exit_code=-15)

        with patch.object(formats, "execute_guarded", side_effect=cancel) as run, self.assertRaises(SystemExit):
            self.render("html", "epub")
        self.assertEqual(run.call_count, 1)
        self.assertFalse(self.output.exists())
        self.assertFalse(self.work.exists())

    def test_success_keeps_snapshots_without_scratch_and_refuses_replacement(self):
        self.build()
        with patch.object(formats, "execute_guarded", side_effect=self.simulate):
            self.render("html")
        report = json.loads((self.output / "reader_render_report.json").read_bytes())
        files = report["format_results"][0]["preserved_artifacts"]
        self.assertEqual(len(files), 2)
        self.assertTrue(all((self.output / item).is_file() for item in files))
        self.assertFalse(self.work.exists())
        self.assertFalse(list(self.root.rglob("*.log")))
        with self.assertRaisesRegex(ValueError, "preserving"):
            self.build()


if __name__ == "__main__":
    unittest.main()
