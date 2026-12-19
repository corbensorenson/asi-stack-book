"""P8 custody checks. Every write is confined to a disposable fixture."""

from importlib.util import find_spec
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))


@unittest.skipUnless(find_spec("pypdf"), "P8 uses the pinned evidence runtime")
class FrozenReader(unittest.TestCase):
    def setUp(self):
        import build_p8_reader_evidence_freeze as builder
        import validate_p8_reader_evidence_freeze as check
        self.builder = builder
        self.check = check
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name).resolve()
        self.edition = self.root / check.EDITION
        self.terminal = self.root / check.TERMINAL
        self.terminal.parent.mkdir()
        shutil.copyfile(check.ROOT / check.TERMINAL, self.terminal)
        self.html = Path("artifacts/asi-stack-reader-v2.2-html.zip")

    def test_existing_edition_verified_once_without_preparation(self):
        check = self.check
        with patch.object(check, "PdfReader", wraps=check.PdfReader) as pdf, \
                patch.object(check, "digest", wraps=check.digest) as digest, \
                patch.object(self.builder, "assemble", side_effect=AssertionError):
            self.assertFalse(self.builder.recover(check.ROOT))
        self.assertEqual(pdf.call_count, 1)
        paths = [c.args[0] for c in digest.call_args_list]
        self.assertEqual(len(paths), len(set(paths)))
        self.assertEqual(len(paths), 93 + int((check.ROOT / check.EDITION / self.html).exists()))

    def test_existing_local_edits_never_trigger_reconstruction(self):
        self.edition.mkdir(parents=True)
        edited = self.edition / "manifest.json"
        edited.write_text("my revision")
        with patch.object(self.builder, "assemble", side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError, "changed P8 record"):
                self.builder.recover(self.root)
        self.assertEqual(edited.read_text(), "my revision")
        self.terminal.write_text("unapproved terminal record")
        with self.assertRaisesRegex(ValueError, "terminal record"):
            self.builder.recover(self.root)
        self.assertEqual(edited.read_text(), "my revision")

    def test_missing_optional_html_and_changed_pdf(self):
        check = self.check
        shutil.copytree(check.ROOT / check.EDITION, self.edition, ignore=shutil.ignore_patterns(self.html.name))
        self.assertEqual(check.verify(self.root), [])
        (self.edition / self.html).write_bytes(b"unexpected")
        self.assertIn("html artifact digest mismatch", check.verify(self.root))
        pdf = next((self.edition / "artifacts").glob("*.pdf"))
        pdf.write_bytes(b"changed")
        with patch.object(check, "PdfReader", side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError, "pdf artifact"):
                check.verify(self.root)

    def test_recovery_is_disposable_and_cannot_replace_a_late_arrival(self):
        def assemble(folder):
            archive = folder / self.check.EDITION / self.html
            archive.parent.mkdir(parents=True)
            archive.write_bytes(b"fixture")

        def compete(_):
            self.edition.mkdir(parents=True)
            (self.edition / "mine").write_text("competing output")

        with patch.object(self.builder, "check_inputs"), patch.object(self.builder, "assemble", side_effect=assemble):
            with patch.object(self.builder, "require_verified", side_effect=KeyboardInterrupt):
                with self.assertRaises(KeyboardInterrupt):
                    self.builder.recover(self.root)
            self.assertFalse(self.edition.exists())
            self.assertFalse((self.root / "build/.book-rehearsal").exists())
            with patch.object(self.builder, "require_verified", side_effect=compete):
                with self.assertRaises(OSError):
                    self.builder.recover(self.root)
        self.assertEqual((self.edition / "mine").read_text(), "competing output")
        self.assertFalse((self.root / "build/.book-rehearsal").exists())
