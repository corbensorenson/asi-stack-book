"""A replay cannot silently substitute the active checkout or retain changed inputs."""

from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.artifact_reality_refinement import replay_checkpoints as history


class HistoricalInputs(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name)
        self.work = self.path / "inputs"
        self.work.mkdir()
        (self.work / "file").write_text("a")
        self.expected = history.fingerprint(self.work, ["file"])
        (self.work / "file").unlink()
        self.work.rmdir()

    def exercise(self, *, before="a", after="a", status="passed"):
        def copy(*args, cwd=None, data=None):
            if args[0] == "init":
                (cwd / ".git/objects/info").mkdir(parents=True)
            if args[0] == "checkout-index":
                (cwd / "file").write_text(before)
            if args[:2] == ("rev-parse", "HEAD"):
                return b"example\n"
            return b""

        def run(command, *, cwd, log, timeout, max_log_bytes):
            self.assertEqual(sys.executable, command[0])
            self.assertEqual(150, timeout)
            self.assertEqual(self.work, cwd)
            (cwd / "file").write_text(after)
            log.write_text(status)
            return {"status": status}

        with (patch.object(history, "git", side_effect=copy), patch.object(history, "selected_inputs", return_value=["file"]),
              patch.object(history, "execute", side_effect=run) as invoked, redirect_stdout(StringIO())):
            self.invoked = invoked
            return history.replay("example", self.expected, self.path)

    def test_wrong_revision_never_runs(self):
        with self.assertRaisesRegex(ValueError, "before replay"):
            self.exercise(before="changed")
        self.invoked.assert_not_called()

    def test_child_edit_rejects_a_pass(self):
        with self.assertRaisesRegex(ValueError, "changed during"):
            self.exercise(after="changed")

    def test_timeout_cannot_pass(self):
        self.assertFalse(self.exercise(status="timeout"))

    def test_missing_file_does_not_hash_as_an_empty_selection(self):
        with self.assertRaisesRegex(ValueError, "missing"):
            history.fingerprint(self.path, ["absent"])

    def test_matching_checkout(self):
        self.assertTrue(self.exercise())
