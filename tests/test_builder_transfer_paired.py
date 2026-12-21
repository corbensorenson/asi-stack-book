"""Fictional assignment, masking, coverage and withheld outcomes."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[1]/"experiments/builder_transfer"
with patch.dict(sys.modules), patch.object(sys, "path", [str(BASE), *sys.path]):
    for name in ("calibrate","policy","stress","pilot","paired_rehearsal"):
        sys.modules.pop(name,None)
    import paired_rehearsal as testbed


class Rehearsal(unittest.TestCase):
    def test_assignment_and_masking(self):
        ids = set()
        for population in ("agents","humans"):
            rows = list(testbed.schedule(population))
            self.assertEqual(len(rows),48)
            for i in range(0,48,2):
                first, second = rows[i:i+2]
                self.assertNotIn(first["slot"],ids)
                ids.add(first["slot"])
                self.assertEqual(first["slot"],second["slot"])
                self.assertNotEqual(first["item"],second["item"])
                self.assertEqual(second["parts"],["project","prompt"])
                masked, cost = testbed.mock(i,first)
                self.assertEqual(set(masked),{"item","answer","reviews"})
                with self.assertRaises(ValueError):
                    testbed.grade(masked,cost|{"seconds":-1},population)
            for i in range(0,48,6):
                self.assertEqual({x["arm"] for x in rows[i:i+6]},set(testbed.v1.ARMS))

    def test_no_outcome_and_missing_is_not_loss(self):
        for population in ("agents","humans"):
            summary = testbed.report(population)
            self.assertEqual(summary["outcome"],"unmeasured")
            self.assertFalse(summary["adoption"])
            for arm in testbed.v1.ARMS:
                self.assertEqual(sum(summary["transitions"][arm].values()),8)
                for row in summary["phases"][arm]:
                    self.assertEqual(row["eligible"],8)
                    self.assertEqual("tokens" in row,population=="agents")
            transitions = summary["transitions"].values()
            totals = {k:sum(arm[k] for arm in transitions)
                      for k in ("incomplete","retained","lost","recovered","neither")}
            self.assertEqual(totals,dict(incomplete=12,retained=3,lost=3,recovered=3,neither=3))
        with self.assertRaises(ValueError):
            testbed.report("pooled")
