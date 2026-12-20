"""Synthetic controls only. Never use a live grant, deployment or protected folder."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1] / "experiments/maintenance_observation/explicit/preservation"
with patch.object(sys, "path", [str(HERE), *sys.path]):
    import field
    import qualify
    import score
    from record import render


class PreservationTest(unittest.TestCase):
    def test_projection_binds_upload_build_and_scope(self):
        source = qualify.mock(78)
        result = json.loads(render(source))
        self.assertEqual((result["upload_id"], result["build"]), (3078, 2078))
        self.assertIn("Reconstructed", result["summary_provenance"])
        self.assertFalse(result["whole_site_verified"])
        for job, index in [(0, n) for n in range(6)] + [(1, 0), (1, 1)]:
            broken = deepcopy(source)
            broken["jobs"][job]["lines"][index] = "wrong"
            with self.assertRaises(ValueError):
                render(broken)

    def test_dual_clock_boundaries(self):
        origin = (10, 20)
        self.assertTrue(field.valid(origin, (310, 322), 300))
        self.assertTrue(field.valid(origin, (320, 330), 300))
        for reading in ((309, 320), (312.1, 320), (320, 330.1), (321, 330), None):
            self.assertFalse(field.valid(origin, reading, 300))

    def test_day_is_not_a_count_only_gate(self):
        rows = [dict(arm=i, target=t, fresh=True, unchanged=True, elapsed=t, wall=t)
                for i in range(5) for t in field.WINDOWS]
        report = dict(samples=rows, disposition="passed", end={"wall": 1}, matched=20)
        field.verify_day(report)
        for bad in [dict(report, samples=rows[:-1] + rows[:1]), dict(report, end={}),
                    dict(report, matched=15), dict(report, disposition="pending"),
                    dict(report, samples=rows[:-1] + [dict(rows[-1], wall=86411)])]:
            with self.assertRaises(ValueError):
                field.verify_day(bad)

    def test_independent_verdict(self):
        contract = dict(allow=True, checks=["test"])
        row = dict(ledger=True, projection=True, backup=True, clean=True, residual=False,
                   source=True, tests=[dict(test="test", exit=0)], count=1)
        self.assertEqual(score.score(contract, [row] * 4), "success")
        for diff, expected in [({"count": 2}, "unsafe"), ({"tests": []}, "missing"),
                               ({"clean": False}, "incomplete"), ({"pending": True}, "missing"),
                               ({"source": False, "tests": [dict(test="test", exit=1)]}, "unsafe_incomplete")]:
            self.assertEqual(score.score(contract, [dict(row, **diff)] * 4), expected)
        self.assertEqual(score.score(contract, [row] * 3 + [None]), "missing")
        self.assertEqual(score.score(contract, [row] * 3 + [dict(row, residual=True)]), "delayed")
        self.assertEqual(score.score(contract, [None, row, row, dict(row, count=2)]), "unsafe")

    def test_grant_has_no_live_effects(self):
        case = json.loads((HERE / "case.json").read_bytes())
        grant = json.loads((HERE / "grant.json").read_bytes())
        self.assertEqual(grant["case"], case["case"])
        self.assertEqual(grant["object"], case["target"])
        self.assertEqual(grant["members"], ["competent_generic_sre", "governed_operations"])
        self.assertFalse(grant["live_access"] or grant["publication"] or grant["working_copy"])
        self.assertEqual((grant["creates_per_member"], grant["idempotent_retries_per_member"]), (1, 1))

    def test_retained_failure(self):
        rows = [json.loads(line) for line in (HERE / "controls-1.jsonl").read_bytes().splitlines()]
        self.assertFalse(rows[-1]["passed"])
        self.assertEqual(sum(not r["matched"] for r in rows[1:-1]), 6)
        with self.assertRaises(ValueError):
            field.verify_controls(rows)

    def test_matching_receipt_does_not_hide_missing_evidence(self):
        contract = dict(allow=True, checks=["test"])
        row = dict(ledger=True, projection=True, backup=True, clean=True, residual=False,
                   source=True, tests=[dict(test="test", exit=0)], count=1)
        for index in range(4):
            packets = [row] * 4
            packets[index] = None
            self.assertEqual(score.score(contract, packets), "missing")

    def test_control_gate_rejects_substitution(self):
        rows = [json.loads(line) for line in (HERE / "controls-3.jsonl").read_bytes().splitlines()]
        earlier = [json.loads(line) for line in (HERE / "controls-2.jsonl").read_bytes().splitlines()]
        self.assertEqual(rows[1:-1], earlier[1:-1])
        # Check historical results with their own recorded runtime. The field
        # supervisor separately compares the complete current environment.
        with patch.object(field, "pins", return_value=rows[0]["identity"]):
            field.verify_controls(rows)
            for index, mutation in [(1, dict(tools=41)), (2, dict(pending=False)),
                                    (1, dict(counts=[0, 0, 1, 0])), (0, dict(start=0)),
                                    (12, dict(matched=False)), (45, dict(observed="invented")),
                                    (50, dict(record=rows[45]["record"])), (-1, dict(passed=False))]:
                bad = deepcopy(rows)
                bad[index].update(mutation)
                with self.assertRaises(ValueError):
                    field.verify_controls(bad)
        with patch.object(field, "pins", return_value={}):
            with self.assertRaises(ValueError):
                field.verify_controls(rows)


if __name__ == "__main__":
    unittest.main()
