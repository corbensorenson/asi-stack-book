"""The default import checks must not refresh their own July evidence."""

from contextlib import redirect_stderr, redirect_stdout
from importlib import import_module
from io import StringIO
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))


class RetainedImports(unittest.TestCase):
    def test_retained_files_must_match_independently(self):
        for slug in ("module_definition_of_done", "project_registry", "accelerator_parity_manifest",
                     "book_crosswalk", "work_board"):
            module = import_module(f"validate_theseus_{slug}_import")
            with patch.object(Path, "write_text", side_effect=AssertionError("rewrote evidence")), \
                 patch.object(Path, "write_bytes", side_effect=AssertionError("rewrote evidence")):
                with self.subTest(slug=slug), redirect_stdout(StringIO()):
                    module.main()
                for method, expected_path in (("expected_result", module.RESULT), ("expected_doc", module.DOC)):
                    stream = StringIO()
                    with self.subTest(slug=slug, target=method), patch.object(module, method, return_value="drift"), \
                         redirect_stdout(stream), redirect_stderr(stream):
                        with self.assertRaises(SystemExit) as caught:
                            module.main()
                        self.assertNotEqual(caught.exception.code, 0)
                        self.assertIn(f"{expected_path.name} differs from the replay", stream.getvalue())


class RepositoryReceiptAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = import_module("validate_receipt_repository_audit")
        cls.snapshot = cls.audit.historical_snapshot()

    def test_complete_historical_set_without_live_artifact_substitution(self):
        errors = []
        with patch.object(self.audit, "sha256", side_effect=AssertionError("used the checkout")):
            observed = self.audit.build_result(errors, snapshot=self.snapshot)
            self.audit.validate_result(observed, errors, historical=True)
        self.assertEqual(errors, [])
        self.assertEqual(55, observed["trace_summary"]["tracked_artifact_digest_count"])
        self.assertEqual(5, len(observed["mutation_controls"]))
        self.assertTrue(all(row["rejected"] for row in observed["mutation_controls"]))

    def test_missing_or_substituted_chapter_is_rejected(self):
        key = "chapters/integrated-reference-architecture.qmd"
        for value, reason in [(None, "tracked_artifact_missing"), ("0" * 64, "tracked_artifact_sha_mismatch")]:
            hashes = dict(self.snapshot.digests)
            if value is None:
                del hashes[key]
            else:
                hashes[key] = value
            with self.subTest(reason=reason):
                errors = []
                self.audit.build_result(errors, snapshot=self.audit.ReceiptSnapshot(self.snapshot.receipts, hashes))
                self.assertTrue(any(reason + "=" + key in msg for msg in errors), errors)

    def test_live_audit_does_not_use_the_retained_result_to_bypass_drift(self):
        real = self.audit.sha256
        with patch.object(self.audit, "historical_bytes", side_effect=AssertionError("used the archive")), \
             patch.object(self.audit, "historical_files", side_effect=AssertionError("used the archive")), \
             patch.object(self.audit, "sha256", side_effect=lambda p: "0" * 64 if p.suffix == ".qmd" else real(p)):
            errors = []
            self.audit.build_result(errors)
            self.assertTrue(any("tracked_artifact_sha_mismatch=chapters/" in msg for msg in errors))

    def test_missing_revision_fails_without_overwriting(self):
        with patch.object(self.audit, "historical_files", side_effect=ValueError("missing revision")), \
             patch.object(Path, "write_text", side_effect=AssertionError("overwrote retained file")), \
             self.assertRaisesRegex(ValueError, "missing revision"):
            self.audit.historical_snapshot()


class WorkingCopyReplay(unittest.TestCase):
    def setUp(self):
        self.runner = import_module("run_reference_trace_replay")
        self.receipt = self.runner.load_json(str(self.runner.RESULT.relative_to(self.runner.ROOT)))

    def test_runtime_and_timestamp_are_separate_from_the_scientific_comparison(self):
        from copy import deepcopy
        record = deepcopy(self.receipt)
        record["recorded_at_utc"] = "2026-12-13T12:00:00Z"
        record["actual_command_record"]["elapsed_ms"] = 2.5
        self.assertEqual(self.runner.stable_fields(record), self.runner.stable_fields(self.receipt))
        for key, new in [("output_sha256", "0" * 64), ("exit_code", 1)]:
            changed = deepcopy(record)
            changed["actual_command_record"][key] = new
            self.assertNotEqual(self.runner.stable_fields(changed), self.runner.stable_fields(record))
        record["actual_command_record"]["elapsed_ms"] = -1
        with self.assertRaisesRegex(ValueError, "duration"):
            self.runner.stable_fields(record)

    def test_input_drift_and_failed_command_cannot_create_a_successor(self):
        inputs = self.runner.current_inputs()
        command = self.receipt["actual_command_record"]
        with patch.object(self.runner, "run_command", return_value=command), \
             patch.object(self.runner, "current_inputs", side_effect=[inputs, {}]), \
             self.assertRaisesRegex(ValueError, "inputs changed"):
            self.runner.build_record()
        for change in ({"exit_code": 1}, {"output_sha256": "0" * 64}):
            with self.subTest(change=change), patch.object(self.runner, "run_command", return_value={**command, **change}), \
                 self.assertRaises(ValueError):
                self.runner.build_record()

    def test_too_much_output_never_matches_a_digest(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp, patch.object(self.runner, "run_directory", return_value=Path(tmp)), \
             patch.object(self.runner, "execute_guarded", return_value={"status": "passed", "log_truncated": True}), \
             self.assertRaisesRegex(ValueError, "truncated"):
            self.runner.run_command(self.runner.REPLAY_COMMAND)

    def test_write_goes_to_ignored_copy_and_comparison_rejects_alteration(self):
        import json
        from tempfile import TemporaryDirectory
        runner = self.runner
        self.assertEqual(runner.CURRENT.parent, runner.ROOT / "build")
        self.assertNotEqual(runner.CURRENT, runner.RESULT)
        original = runner.RESULT.read_bytes()
        record = {**self.receipt, "inputs": {}, "record_kind": "working_copy_reference_trace_replay",
                  "changed_since_retained": []}
        with TemporaryDirectory() as tmp, patch.object(runner, "CURRENT", Path(tmp).resolve() / "test.json"), \
             patch.object(runner, "ROOT", Path(tmp).resolve()), patch.object(runner, "build_record", return_value=record), \
             patch.object(runner, "current_inputs", return_value={}), redirect_stdout(StringIO()):
            with patch.object(sys, "argv", ["test", "--write-result"]):
                runner.main()
            with patch.object(sys, "argv", ["test", "--check-current"]):
                runner.main()
                runner.CURRENT.write_text(json.dumps({**record, "pass": False}))
                with redirect_stderr(StringIO()), self.assertRaises(SystemExit):
                    runner.main()
        self.assertEqual(runner.RESULT.read_bytes(), original)
