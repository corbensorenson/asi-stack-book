"""Operator accounting controls, never field measurements or host-day readings."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from experiments.maintenance_observation.explicit import activity


class ActivityTests(unittest.TestCase):
    def setUp(self):
        private = TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.paths = [Path(private.name) / lane for lane in activity.LANES]
        self.digest = "1" * 64

    def test_entry_paid_by_each_option_and_once_in_study(self):
        entry, ordinary, handoff = self.paths
        # Deterministic unit inputs only. Both arms spend one minute intervening.
        ticks = [v * 60_000_000_000 for v in range(1, 12)]
        with patch.object(activity, "monotonic_ns", side_effect=ticks), \
                patch.object(activity, "time_ns", side_effect=ticks):
            activity.record(entry, "begin", "entry", self.digest, "operator")
            activity.record(entry, "end", "attested")
            for path in (ordinary, handoff):
                activity.record(path, "begin", path.name, self.digest, "automatic")
                activity.record(path, "mark", "intervention", "operator")
                if path == handoff:
                    activity.record(path, "mark", "upkeep", "operator")
                activity.record(path, "mark", "waiting", "automatic")
                activity.record(path, "end", "attested")
        result = activity.pair(self.paths)
        self.assertEqual(result["study_active_minutes"], 4)
        self.assertEqual(result["standalone_active_minutes"], dict(ordinary=2, handoff=3))
        self.assertIs(result["no_extra_operator_time"], False)
        self.assertEqual([r["operator_intervention_count"] for r in result["receipts"]], [0, 1, 1])
        self.assertEqual(result["receipts"][1]["completed_intervals_ns"]["automatic"]["waiting"],
                         60_000_000_000)

    def test_absent_coverage_is_not_free(self):
        for mode, stop in (("unknown", "attested"), ("automatic", "incomplete"),
                           ("operator", None)):
            with TemporaryDirectory() as tmp:
                path = Path(tmp) / "entry"
                activity.record(path, "begin", "entry", self.digest, mode)
                if stop:
                    activity.record(path, "end", stop)
                for key in ("operator_intervention_count", "active_ns"):
                    self.assertIsNone(activity.record(path, "report")[key])

    def test_attested_automatic_zero_and_partial_pair(self):
        for path in self.paths:
            activity.record(path, "begin", path.name, self.digest, "automatic")
        for path in self.paths[:2]:
            activity.record(path, "end", "attested")
        partial = activity.pair(self.paths)
        self.assertEqual(partial["standalone_active_minutes"], dict(ordinary=0, handoff=None))
        self.assertIsNone(partial["no_extra_operator_time"])
        activity.record(self.paths[-1], "end", "attested")
        self.assertIs(activity.pair(self.paths)["no_extra_operator_time"], True)

    def test_single_owner_and_event_binding(self):
        for path in self.paths:
            activity.record(path, "begin", path.name, self.digest, "operator")
        for path in self.paths:
            activity.record(path, "end", "attested")
        with self.assertRaisesRegex(ValueError, "overlap"):
            activity.pair(self.paths)
        with self.assertRaisesRegex(ValueError, "unmatched"):
            activity.pair(self.paths[::-1])
        other = self.paths[-1].with_name("other")
        activity.record(other, "begin", "handoff", "2" * 64, "automatic")
        with self.assertRaisesRegex(ValueError, "unmatched"):
            activity.pair(self.paths[:2] + [other])

    def test_no_overwriting_or_appending_after_closure(self):
        path = self.paths[0]
        activity.record(path, "begin", "entry", self.digest, "operator")
        with self.assertRaises(FileExistsError):
            activity.record(path, "begin", "entry", self.digest, "operator")
        with self.assertRaises(ValueError):
            activity.record(path, "mark", "operation", "automatic")
        activity.record(path, "end", "attested")
        with self.assertRaisesRegex(ValueError, "closed"):
            activity.record(path, "mark", "request", "automatic")
        path.write_bytes(path.read_bytes().replace(b'"operator"', b'"automatic"'))
        with self.assertRaisesRegex(ValueError, "chain"):
            activity.record(path, "report")

    def test_bad_clock_or_file(self):
        path = self.paths[0]
        with patch.object(activity, "monotonic_ns", side_effect=[100, 90]):
            activity.record(path, "begin", "entry", self.digest, "automatic")
            with self.assertRaisesRegex(ValueError, "clock reversed"):
                activity.record(path, "end", "attested")
        self.assertIsNone(activity.record(path, "report")["active_ns"])
        self.paths[1].symlink_to(path)
        with self.assertRaises(OSError):
            activity.record(self.paths[1], "report")
        path.write_bytes(path.read_bytes().rstrip())
        with self.assertRaisesRegex(ValueError, "truncated"):
            activity.record(path, "report")


if __name__ == "__main__":
    unittest.main()
