"""The public rehearsal distinguishes scripts but has no population outcome."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]/"experiments/builder_transfer"
with patch.dict(sys.modules), patch.object(sys, "path", [str(ROOT), *sys.path]):
    for name in ("pilot", "stress", "calibrate", "policy"):
        sys.modules.pop(name, None)
    import pilot


class Pilot(unittest.TestCase):
    def test_scope(self):
        result = pilot.report()
        self.assertEqual((result["humans"], result["agents"], result["adoption"]),
                         ("unmeasured", "unmeasured", False))
        self.assertEqual((result["pilot"]["hours"], result["pilot"]["double_reviews"]), (12, 96))
        self.assertEqual(result["precision_floor"]["families"], 3685)
        self.assertEqual(result["precision_floor"]["hours"], 5527.5)
        rows = result["scripted"]
        self.assertEqual(len(rows), 8)
        self.assertEqual(sum(r["act"] + r["withhold"] for r in rows.values()), 487)
        for r in rows.values():
            self.assertFalse(r["joint"])
            self.assertNotEqual(r["witness"]["actual"], r["witness"]["expected"])
            self.assertLess(max(r["supplied_bytes"]), 48000)

    def test_indistinguishable_control(self):
        with patch.dict(pilot.RIVALS, {"badge": ["eq", "enabled", 1]}):
            with self.assertRaisesRegex(ValueError, "Repair"):
                pilot.report()
