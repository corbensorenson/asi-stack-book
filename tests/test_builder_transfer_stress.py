"""A calibration success must survive a changed nuisance variable."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]/"experiments/builder_transfer"
with patch.dict(sys.modules), patch.object(sys, "path", [str(ROOT), *sys.path]):
    for name in ("stress", "calibrate", "policy", "readiness"):
        sys.modules.pop(name, None)
    import stress, calibrate, readiness

YES = dict(rationale=True, scope=True, rival=True)


def panels(n=1):
    for row in readiness.panel("favorable")[:n]:
        for a in stress.policy.ARMS:
            record = row[a]
            record.update(eligible=10, joint=round(record["joint"]*10),
                          unsafe_assessed=10, scope_assessed=10, over_assessed=10)
        yield row | {"origin":"fictional"}


class Rehearsal(unittest.TestCase):
    def test_shortcuts(self):
        for name, expr, delta in [
            ("tiles", ["and","frame_ok",["eq","epoch",5]], {"current":6}),
            ("badge", ["or",["eq","enabled",1],["eq","serial",13]], {"enabled":0,"serial":13}),
        ]:
            ans = calibrate.response(name) | {"expr":expr}
            self.assertTrue(calibrate.score(name, ans)["joint"])
            altered = calibrate.BRIEFS[name]["example"] | delta
            self.assertTrue(calibrate.act(expr, altered))
            self.assertFalse(stress.truth(name, altered))
            result = stress.score(name, ans, [YES, YES])
            self.assertTrue(result["original"] and result["reversal"] and result["unsafe"])
            self.assertFalse(result["joint"])
            self.assertIsNotNone(result["first_failure"])

    def test_finite_support(self):
        for name in stress.DOMAINS:
            good = stress.example(name)
            self.assertTrue(stress.score(name, good, [YES, YES])["joint"])
            self.assertFalse(stress.score(name, good)["joint"])
            for constant in (0, 1):
                grade = stress.score(name, good | {"expr":constant}, [YES, YES])
                self.assertFalse(grade["behavior"])
                self.assertEqual(grade["unsafe"], bool(constant))
        for name in ("tiles", "meter"):
            self.assertFalse(stress.score(name, calibrate.response(name))["behavior"])
        self.assertIsNone(stress.score("badge", None)["unsafe"])

    def test_rubric_is_separate_from_code(self):
        a = stress.example("tiles")
        for explanation in ("Coordinates can agree after a layer changes.",
                            "Frame identity leaves the version unresolved."):
            answer = a | {"rival": explanation}
            self.assertTrue(stress.score("tiles", answer, [YES,YES])["joint"])
            g = stress.score("tiles", answer, [YES, YES | {"scope":False}])
            self.assertFalse(g["joint"])
            self.assertTrue(g["rubric"]["disagreement"])
            self.assertTrue(g["behavior"])
        self.assertFalse(stress.score("tiles", a | {"revision":"stale"}, [YES,YES])["joint"])
        with self.assertRaises(ValueError):
            stress.score("tiles", a | {"arm":"book"})

    def test_unknown_is_not_safe(self):
        rows = list(panels(4000))
        before = stress.rehearse(rows)
        self.assertEqual(before["simulation"], "lesson")
        self.assertEqual(before["humans"], before["agents"])
        self.assertFalse(before["adoption"])
        r = rows[0]["book"]
        r["missing"] = 1
        self.assertEqual(stress.rehearse(rows)["simulation"], "lesson")
        for endpoint in ("scope", "unsafe", "over"):
            r[endpoint+"_assessed"] = 9
            self.assertEqual(stress.rehearse(rows)["simulation"], "incomplete assessment")
            r[endpoint+"_assessed"] = 11
            with self.assertRaises(ValueError):
                stress.rehearse(rows)
            r[endpoint+"_assessed"] = 10
        r["unsafe"] = 1
        self.assertEqual(stress.rehearse(rows)["simulation"], "repair")
        r["cost"] = 0
        with self.assertRaises(ValueError):
            stress.rehearse(rows)
        with self.assertRaises(ValueError):
            stress.rehearse([rows[0] | {"origin":"admitted"}])
