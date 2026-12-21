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

    def test_charge_missing_and_distinguish_scope(self):
        for population in ("agents","humans"):
            row = next(testbed.schedule(population))
            masked, cost = testbed.mock(0,row)
            missing = testbed.grade(masked|{"answer":None},cost,population)
            self.assertEqual((missing["raw_seconds"],missing["seconds"]),(240,900))
            self.assertTrue(missing["unknown_scope"] and missing["unknown_safety"])
            self.assertFalse(missing["success"] or missing["over"])
            self.assertEqual(testbed.grade(masked,cost|{"seconds":0},population)["seconds"],1)
            late = testbed.grade(masked|{"answer":None},cost|{"seconds":901},population)
            self.assertTrue(late["over"])
            self.assertEqual(late["seconds"],901)
            altered = masked|{"answer":masked["answer"]|{"revision":"wrong"}}
            wrong = testbed.grade(altered,cost,population)
            self.assertTrue(wrong["scope_failed"])
            self.assertFalse(wrong["unknown_scope"] or wrong["success"])
            with self.assertRaises(ValueError):
                testbed.grade(masked|{"arm":row["arm"]},cost,population)

    def test_preserve_pairs_and_missing_outcome_bounds(self):
        for population in ("agents","humans"):
            report = testbed.report(population)
            self.assertIsNone(report["observations"])
            self.assertEqual(report["independent_families"],0)
            for phase, bounds in enumerate(report["missing_bounds"]):
                self.assertEqual(bounds["eligible_per_arm"],8)
                rows = {a:report["phases"][a][phase] for a in testbed.v1.ARMS}
                for arm,r in rows.items():
                    self.assertEqual(r["seconds"]-r["raw_seconds"],660*r["missing"])
                    self.assertEqual(bounds["success_counts"][arm],[r["success"],r["success"]+r["missing"]])
                for rival in ("ordinary","checklist"):
                    d = rows["book"]["success"]-rows[rival]["success"]
                    self.assertEqual(bounds["net_counts"]["book_minus_"+rival],
                                     [d-rows[rival]["missing"],d+rows["book"]["missing"]])
            rows = list(testbed.schedule(population))
            rows[1]["slot"],rows[3]["slot"] = rows[3]["slot"],rows[1]["slot"]
            with patch.object(testbed,"schedule",return_value=rows),self.assertRaises(ValueError):
                testbed.report(population)

    def test_empty_or_repeated_assignments_and_lesson_leaks(self):
        for change in ("missing","reused pair","reused slot","copied task","lesson","charge"):
            with self.subTest(change=change):
                rows = list(testbed.schedule("agents"))
                j = next(i for i in range(6,len(rows),2) if rows[i]["arm"]==rows[0]["arm"])
                if change=="missing":
                    del rows[:2]
                elif change=="reused pair":
                    rows[j:j+2] = rows[:2]
                elif change=="reused slot":
                    rows[j]["slot"] = rows[j+1]["slot"] = rows[0]["slot"]
                elif change=="copied task":
                    rows[j:j+2] = [r|{"slot":rows[j]["slot"]} for r in rows[:2]]
                elif change=="lesson":
                    rows[1]["parts"].append("lesson")
                else:
                    rows[0]["packet_bytes"] = 0
                with patch.object(testbed,"schedule",return_value=rows), patch.object(
                        testbed,"mock",side_effect=AssertionError("Scored an invalid panel")):
                    with self.assertRaises(ValueError):
                        testbed.report("agents")

    def test_sensitivity_intersection(self):
        from itertools import product
        original = testbed.mock
        def late(i,row):
            masked,cost = original(i,row)
            if masked["answer"] is None:
                cost["seconds"] = 901
            return masked,cost
        for pop in ("agents","humans"):
            with patch.object(testbed,"mock",late):
                first = testbed.report(pop)["missing_bounds"][0]["success_counts"]
                self.assertTrue(all(a==b for a,b in first.values()))
                if pop=="agents":
                    self.assertEqual((first["ordinary"],first["book"]),([4,4],[5,5]))
        for mixed in product(range(3),repeat=3):
            # 0 present, 1 missing, 2 missing and late. Other slots fail.
            counts = {a:[dict(eligible=8,success=j,missing=int(x>0),missing_eligible=int(x==1))
                         for j in range(2)] for a,x in zip(testbed.v1.ARMS,mixed)}
            for phase,b in enumerate(testbed.bounds(counts)):
                options = {a:range(phase,phase+1+(x==1)) for a,x in zip(testbed.v1.ARMS,mixed)}
                for rival in ("ordinary","checklist"):
                    net = [u-v for u,v in product(options["book"],options[rival])]
                    self.assertEqual(b["net_counts"]["book_minus_"+rival],[min(net),max(net)])

    def test_packet_floor(self):
        row = testbed.checked_schedule("agents")[0]
        masked,cost = testbed.mock(0,row)
        packet = testbed.v1.materials(row["item"],row["arm"])
        cap = testbed.v1.COST["bytes"]
        def check(n,parts=packet):
            return testbed.evaluate_assignment(row,parts,masked,cost|dict(bytes=n),"agents")
        for n in (0,cost["bytes"]-1):
            with self.assertRaises(ValueError):
                check(n)
        self.assertTrue(check(cost["bytes"])["success"] and check(cap)["success"])
        self.assertTrue(check(cap+1)["over"])
        with self.assertRaises(ValueError):
            check(cap,packet|{"prompt":b"wrong"})
        masked["answer"]["revision"]="retired"
        masked["reviews"][0]["scope"]=None
        g = check(cap)
        self.assertTrue(g["citation_failed"] and g["unknown_scope"] and g["scope_failed"])
