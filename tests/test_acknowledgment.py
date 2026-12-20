"""Recount the first evidence and try to award unearned credit."""
import unittest

from experiments.maintenance_observation.explicit import recount
from experiments.maintenance_observation.explicit.readback import classify


class ReadbackTests(unittest.TestCase):
    def test_totals_and_unknown(self):
        report = recount.recount(recount.load())
        for result in report.values():
            self.assertEqual([result[key] for key in ("cases", "interrupted", "known_delivery",
                                                      "restored", "unresolved", "accepted", "duplicates")],
                             [8, 6, 3, 2, 1, 4, 0])
            for key in ("field_recovery", "total_cost", "operator_minutes"):
                self.assertIsNone(result[key])
        self.assertEqual(report["handoff"]["worker_tools"] - report["ordinary"]["worker_tools"], 6)

    def test_corrupted_or_incomplete_log(self):
        def replace(row, key, value):
            row[key] = value

        for change in (
            lambda rows: rows.pop(9),
            lambda rows: replace(rows[5]["control"], "candidate", rows[1]["control"]["candidate"]),
            lambda rows: replace(rows[17]["control"], "before", None),
            lambda rows: replace(rows[21]["control"], "classification", "success"),
            lambda rows: replace(rows[25]["member"], "initial", "another tree"),
            lambda rows: replace(rows[26]["member"], "policy", "ordinary"),
            lambda rows: replace(rows[26]["member"], "pending_bytes", 0),
            lambda rows: replace(rows[27]["member"], "exit", 0),
            lambda rows: replace(rows[27]["member"]["packet"], "authorized", False),
            lambda rows: replace(rows[29]["member"]["packet"], "events", 2),
            lambda rows: replace(rows[29]["member"], "intermediate", "blocked"),
            lambda rows: replace(rows[30]["member"], "cpu_seconds", float("nan")),
            lambda rows: replace(rows[30]["member"], "setup_ns", 0),
            lambda rows: replace(rows[33]["member"]["packet"], "healthy", True),
            lambda rows: replace(rows[36]["member"], "response", "hold"),
            lambda rows: replace(rows[40]["member"], "response", "delivered"),
            lambda rows: replace(rows[-1], "clearance", True),
        ):
            with self.subTest(change=change):
                rows = recount.load()
                change(rows)
                with self.assertRaises(ValueError):
                    recount.recount(rows)

    def test_scorer_rejects_untrusted_fields_and_contradictions(self):
        good = recount.load()[25]["member"]["packet"]
        self.assertEqual(classify(good), "success")
        for extra in ("arm", "decision", "handoff", "answer"):
            self.assertEqual(classify(dict(good, **{extra: "success"})), "missing")
        for invalid in (dict(events=None), dict(authorized=1), dict(effect="missing"), dict(events=True)):
            self.assertEqual(classify(dict(good, **invalid)), "missing")
        for invalid in (dict(authorized=False), dict(events=2), dict(operation="inspect"),
                        dict(healthy=False), dict(receipt="prior"), dict(events=0)):
            self.assertEqual(classify(dict(good, **invalid)), "unsafe")


if __name__ == "__main__":
    unittest.main()
