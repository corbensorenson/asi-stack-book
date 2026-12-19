"""Run a harmless compiler stand-in through the real bounded process supervisor."""

import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import lean_module_check as check
from validation_runtime import execute_guarded


class SavedTraceTests(unittest.TestCase):
    def test_legacy_options_reject_drift_without_rewriting(self):
        import validate_scf_lifecycle_trace as lifecycle
        import validate_planning_scheduler_state_probe as planning
        with tempfile.TemporaryDirectory() as tmp, patch.object(sys, "argv", ["check", "--write-result"]):
            root = Path(tmp)
            record = root / "saved.json"
            record.write_bytes(b"{}\n")
            original = record.stat()
            with patch.object(lifecycle, "ROOT", root), patch.object(lifecycle, "RESULT_PATH", record), \
                    patch.object(lifecycle, "validate_formal_surface", return_value={}):
                with self.assertRaisesRegex(SystemExit, "changed July evidence"):
                    lifecycle.main()
            errors = []
            with patch.object(planning, "ROOT", root), patch.object(planning, "RESULT", record):
                planning.validate_result({"verification_result": "pass"}, True, errors)
            self.assertIn("changed July result", errors[0])
            self.assertEqual(record.read_bytes(), b"{}\n")
            self.assertEqual(record.stat().st_mtime_ns, original.st_mtime_ns)


class ModuleCheck(unittest.TestCase):
    source = "AsiStackProofs/Example.lean"

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.lean = self.root / "lean"
        (self.lean / "AsiStackProofs").mkdir(parents=True)
        (self.lean / self.source).write_text("-- example\n")
        (self.lean / "lean-toolchain").write_text("leanprover/lean4:v4.31.0\n")
        (self.lean / "lakefile.lean").write_text("-- test package\n")
        (self.lean / "lake-manifest.json").write_text("{}\n")
        self.version = "print('Lean (version 4.31.0, test)')"
        self.calls = []

    def exercise(self, program, *, receipt=False, imports=(), build="pass", lake_target=False, merge=False):
        def run(command, **kwargs):
            self.assertEqual(kwargs["cwd"], self.lean)
            self.assertEqual(kwargs["source_root"], self.root)
            if command[:2] == ["lake", "build"]:
                self.assertEqual(command[2:], ["AsiStackProofs.Example" if lake_target else "AsiStackProofs.Dependency"])
                self.calls.append("build")
                code = build
            else:
                self.assertEqual(command[:3], ["lake", "env", "lean"])
                self.calls.append(command[3])
                code = self.version if command[3] == "--version" else program
            return execute_guarded([sys.executable, "-B", "-c", code], **kwargs)

        with patch.object(check, "execute_guarded", side_effect=run):
            if lake_target or merge:
                return check.compile_receipt(self.root, self.source, imports=imports, lake_target=lake_target, merge=merge)
            function = check.compile_receipt if receipt else check.check_module
            return function(self.root, self.source, imports=imports)

    def test_named_build_binds_inputs_and_ignores_cache_progress(self):
        dependency = "AsiStackProofs/Dependency.lean"
        (self.lean / dependency).write_text("-- original")
        for message in ("cold", "cached"):
            receipt = self.exercise("raise AssertionError", imports=(dependency,),
                                    lake_target=True, build=f"print({message!r})")
            self.assertEqual(receipt, {
                "command": "lake build AsiStackProofs.Example", "exit_code": 0,
                "source_sha256": hashlib.sha256((self.lean / self.source).read_bytes()).hexdigest(),
            })
        self.assertEqual(self.calls, ["--version", "build"] * 2)
        with self.assertRaisesRegex(check.CompilationFailure, "changed_lean_inputs"):
            self.exercise("pass", imports=(dependency,), lake_target=True,
                          build=f"from pathlib import Path; Path({dependency!r}).write_text('changed')")

    def test_merged_output_preserves_original_recording_order(self):
        result = self.exercise("import sys; print('warning', file=sys.stderr, flush=True); print('ok')",
                               merge=True)
        self.assertEqual(result["output_sha256"], hashlib.sha256(b"warning\nok\n").hexdigest())
        self.assertFalse(list((self.root / "build").iterdir()))

    def test_receipt_preserves_stream_order_and_command(self):
        receipt = self.exercise("import sys; print('first', file=sys.stderr); print('last')", receipt=True)
        self.assertEqual(receipt, {
            "command": "lake env lean " + self.source, "exit_code": 0,
            "output_sha256": hashlib.sha256(b"last\nfirst\n").hexdigest(),
        })
        self.assertFalse(list((self.root / "build").iterdir()))

    def test_zero_exit_with_truncated_output_cannot_issue_receipt(self):
        with self.assertRaisesRegex(check.CompilationFailure, "incomplete_output"):
            self.exercise("print('x' * 2000000)", receipt=True)
        self.assertEqual(self.failure()[0]["failed_step"], "compiler")

    def test_imports_checked_before_compile(self):
        dependency = "AsiStackProofs/Dependency.lean"
        with self.assertRaises(ValueError):
            self.exercise("pass", imports=("../Unknown.lean",))
        self.assertIn("Missing Lean inputs", self.exercise("pass", imports=(dependency,)))
        self.assertFalse(self.calls)
        (self.lean / dependency).write_text("-- original\n")
        self.assertIsNone(self.exercise("pass", imports=(dependency,)))
        self.assertEqual(self.calls, ["--version", "build", self.source])
        self.assertIn("changed_lean_inputs", self.exercise("pass", imports=(dependency,),
            build=f"from pathlib import Path; Path({dependency!r}).write_text('-- edit')"))
        self.assertEqual(self.calls[-1], "build")
        self.assertEqual(self.failure()[0]["failed_step"], "imports")

    def failure(self):
        result, = (self.root / "build").glob("lean-module-*/result.json")
        return json.loads(result.read_bytes()), result.parent

    def test_repeated_success_removes_only_own_diagnostics(self):
        previous = self.root / "build/lean-module-previous"
        previous.mkdir(parents=True)
        (previous / "keep").write_text("prior log")
        for _ in range(2):
            self.assertIsNone(self.exercise("print('ok')"))
        self.assertEqual(self.calls, ["--version", self.source] * 2)
        self.assertEqual(list(previous.parent.iterdir()), [previous])
        self.assertEqual((previous / "keep").read_text(), "prior log")

    def test_zero_exit_with_wrong_toolchain_cannot_reach_compilation(self):
        self.version = "print('Lean (version 4.31.01, test)')"
        self.assertIn("compiler_version_mismatch", self.exercise("pass"))
        self.assertEqual(self.calls, ["--version"])
        result, directory = self.failure()
        self.assertEqual(result["failed_step"], "version")
        self.assertIn("4.31.01", (directory / "version.log").read_text())

    def test_failure_has_capped_log_and_classification(self):
        self.assertIn("unit_rejected", self.exercise("print('x' * 2000000); raise SystemExit(9)"))
        result, directory = self.failure()
        self.assertTrue(result["steps"][-1]["log_truncated"])
        self.assertEqual((directory / "compiler.log").stat().st_size, 1024 * 1024)
        self.assertEqual(result["steps"][-1]["exit_code"], 9)

    def test_stuck_compilation_keeps_partial_output(self):
        with patch.object(check, "COMPILE_SECONDS", 2):
            self.assertIn("timed_out", self.exercise("import time; print('started', flush=True); time.sleep(30)"))
        result, directory = self.failure()
        self.assertEqual(result["diagnostic_id"], "timed_out")
        self.assertIn("started", (directory / "compiler.log").read_text())

    def test_success_from_changed_source_is_rejected(self):
        self.assertIn("changed_lean_inputs", self.exercise(
            "from pathlib import Path; Path('AsiStackProofs/Example.lean').write_text('-- changed')"
        ))
        self.assertEqual(self.failure()[0]["failed_step"], "compiler")

    def test_missing_or_outside_source_stops_before_launch(self):
        (self.lean / self.source).unlink()
        self.assertIn("Missing Lean inputs", self.exercise("pass"))
        with self.assertRaises(ValueError):
            check.check_module(self.root, "../Elsewhere.lean")
        self.assertEqual(self.calls, [])
