"""Recovery must use the owner's proposal and retain conflicts after a hard stop."""

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_tested_site_bundle as bundle
from projection_files import file_identity
from projection_recovery import resume


class InterruptedRefresh(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.stage = self.root / "build/.test-incomplete"
        self.stage.mkdir(parents=True)
        self.note = self.root / "report.md"
        self.record = self.root / "manifest.json"
        self.stable = self.root / "stable.md"
        self.stable.write_text("unchanged")
        # The first exchange has already succeeded. The manifest is last,
        # even if the caller put it first in its mapping.
        self.outputs = {self.record: "new manifest", self.note: "new report", self.stable: "unchanged"}
        rows = []
        for index, path in enumerate((self.note, self.record)):
            slot = self.stage / str(index)
            path.write_text("previous " + path.name)
            slot.write_text(self.outputs[path])
            rows.append({"path": path.name, "slot": slot.name, "before": file_identity(path, 1024),
                         "after": file_identity(slot, 1024)})
        self.journal = self.stage / "staging.json"
        self.journal.write_text(json.dumps({"manifest": self.record.name, "state": "incomplete", "files": rows}))
        bundle.exchange_directories(self.stage / "0", self.note)
        self.enterContext(redirect_stdout(io.StringIO()))

    def finish(self, rebuild=None):
        return resume(self.root, self.stage, self.record, self.outputs, rebuild or self.outputs.copy)

    def test_stop_before_first_exchange_keeps_manifest_last_on_resume(self):
        bundle.exchange_directories(self.stage / "0", self.note)
        exchange = bundle.exchange_directories
        with patch.object(bundle, "exchange_directories", wraps=exchange) as calls:
            self.assertEqual(self.finish(), 2)
        self.assertEqual([call.args[1] for call in calls.call_args_list], [self.note, self.record])

    def test_edit_during_recovery_stops_before_manifest(self):
        bundle.exchange_directories(self.stage / "0", self.note)
        exchange = bundle.exchange_directories

        def edit(left, right):
            exchange(left, right)
            self.stable.write_text("author change")

        with patch.object(bundle, "exchange_directories", side_effect=edit), self.assertRaisesRegex(
                ValueError, "unchanged output"):
            self.finish()
        self.assertEqual(self.record.read_text(), "previous manifest.json")
        self.assertEqual(self.stable.read_text(), "author change")
        self.assertTrue(self.journal.is_file())

    def test_repeated_interruption_does_not_exchange_installed_file_again(self):
        first = self.note.stat().st_ino
        before = self.stable.stat().st_ino
        exchange = bundle.exchange_directories

        def stop(left, right):
            self.assertEqual(right, self.record)
            exchange(left, right)
            raise KeyboardInterrupt

        with patch.object(bundle, "exchange_directories", side_effect=stop), self.assertRaises(KeyboardInterrupt):
            self.finish()
        self.assertEqual((self.stage / "1").read_text(), "previous manifest.json")
        with patch.object(bundle, "exchange_directories", side_effect=AssertionError):
            self.assertEqual(self.finish(), 0)
        self.assertEqual(first, self.note.stat().st_ino)
        self.assertEqual(before, self.stable.stat().st_ino)
        self.assertFalse(self.stage.exists())

    def test_conflicting_edit_and_source_drift_do_not_destroy_either_version(self):
        self.note.write_text("author edit")
        with self.assertRaisesRegex(ValueError, "conflict"):
            self.finish()
        self.assertEqual(self.note.read_text(), "author edit")
        self.assertEqual((self.stage / "0").read_text(), "previous report.md")
        self.note.write_text(self.outputs[self.note])
        with self.assertRaisesRegex(ValueError, "inputs changed"):
            self.finish(lambda: {**self.outputs, self.note: "other source"})
        self.assertEqual(self.record.read_text(), "previous manifest.json")
        self.assertEqual(self.finish(), 1)

    def test_untouched_output_and_retained_bytes_are_both_required(self):
        self.stable.write_text("edited")
        with self.assertRaisesRegex(ValueError, "unchanged output"):
            self.finish()
        self.stable.write_text("unchanged")
        (self.stage / "0").unlink()
        with self.assertRaisesRegex(ValueError, "missing previous"):
            self.finish()
        self.assertEqual(self.record.read_text(), "previous manifest.json")

    def test_different_inode_substituted_before_retry(self):
        new = self.root / "other"
        new.write_bytes(self.record.read_bytes())
        new.replace(self.record)
        with self.assertRaisesRegex(ValueError, "conflict"):
            self.finish()
        self.assertTrue((self.stage / "1").is_file())

    def test_journal_cannot_select_another_file_or_a_different_order(self):
        data = self.journal.read_text()
        for key, value in (("path", "../outside"), ("slot", "../other"), ("path", self.record.name),
                           ("before", [False, 1, 2, "a" * 64])):
            changed = json.loads(data)
            changed["files"][0][key] = value
            self.journal.write_text(json.dumps(changed))
            with self.subTest(key=key, value=value), self.assertRaisesRegex(ValueError, "interrupted"):
                self.finish()
        self.assertEqual(self.record.read_text(), "previous manifest.json")
        self.journal.write_text(data)
        (self.stage / "personal").write_text("hold")
        with self.assertRaisesRegex(ValueError, "unexpected files"):
            self.finish()
        self.assertEqual((self.stage / "personal").read_text(), "hold")

    def test_partial_final_cleanup_is_recoverable_after_full_acceptance(self):
        bundle.exchange_directories(self.stage / "1", self.record)
        (self.stage / "0").unlink()
        self.assertEqual(self.finish(), 0)
        self.assertFalse(self.stage.exists())
        for path, text in self.outputs.items():
            self.assertEqual(path.read_text(), text)

    def test_new_destination_uses_no_replace(self):
        data = json.loads(self.journal.read_bytes())
        data["files"][1]["before"] = None
        self.journal.write_text(json.dumps(data))
        self.record.unlink()
        self.assertEqual(self.finish(), 1)
        self.assertEqual(self.record.read_text(), "new manifest")


class DependentBuilds(unittest.TestCase):
    def test_interrupted_claim_build_blocks_the_contract_handoff_and_reader(self):
        import build_chapter_substance_contract as chapter
        import build_human_reader_current as reader
        import build_p6_9_proof_evidence_handoff as handoff

        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        pending = root / "build/.claim-census-incomplete"
        pending.mkdir(parents=True)
        with patch.object(chapter, "ROOT", root), patch.object(sys, "argv", ["chapter"]), \
                patch.object(chapter, "build", side_effect=AssertionError), self.assertRaisesRegex(ValueError, "claim-census"):
            chapter.main()
        for owner, install in ((handoff, handoff.main), (reader, reader.install_current)):
            with patch.object(owner, "ROOT", root), patch.object(owner, "build", side_effect=AssertionError), \
                    self.assertRaisesRegex(ValueError, "claim-census"):
                install()
        self.assertTrue(pending.exists())

    def test_reader_registration_preserves_reviewed_override_and_execution(self):
        import register_human_reader_current_validator as registration

        root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        path = root / "registry.json"
        override = root / "contracts.json"
        override.write_bytes(registration.OVERRIDES.read_bytes())
        expected = registration.REGISTRY.read_bytes()
        data = json.loads(expected)
        row = next(u for u in data["units"] if u["script"] == registration.SCRIPT)
        row["input_artifacts"] = ["book_structure.json"]
        path.write_text(json.dumps(data))
        with patch.multiple(registration, ROOT=root, REGISTRY=path, OVERRIDES=override), redirect_stdout(io.StringIO()):
            registration.main()
            self.assertEqual(path.read_bytes(), expected)
            before = path.stat()
            registration.main()
            self.assertEqual(path.stat().st_ino, before.st_ino)
        self.assertEqual(override.read_bytes(), registration.OVERRIDES.read_bytes())
