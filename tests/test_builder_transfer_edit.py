import json
from pathlib import Path
import sys
from unittest.mock import patch
import unittest

BASE = Path(__file__).resolve().parents[1]/"experiments/builder_transfer"
with patch.dict(sys.modules), patch.object(sys,"path",[str(BASE),*sys.path]):
    import edit_lab as lab


class Edit(unittest.TestCase):
    def test_recount_and_rival(self):
        records = json.loads(json.dumps(lab.run()))
        with patch.object(lab,"trial",side_effect=AssertionError), patch.object(lab,"solve",side_effect=AssertionError):
            result = lab.recount(records)
        self.assertEqual(len(records),48)
        self.assertFalse(any(lab.verdict(b) for b in result.values()))
        self.assertTrue(lab.verdict(result["bay"],("unchanged","hand","original")))
        for target, n in zip(lab.TARGETS,(9,10)):
            scores = result["bay"][target]
            self.assertEqual((scores["successor"]["fresh"],scores["guided"]["fresh"]), (n,n))
            self.assertEqual((scores["successor"]["cost"],scores["guided"]["cost"]), (25,40))
            self.assertEqual(scores["successor"]["lead"],0)
            self.assertEqual(result["default"][target]["hand"]["fresh"], n)
            self.assertEqual(result["temporary"][target]["successor"]["old_losses"],4)
            self.assertEqual(max(r["fresh"] for r in result["closure"][target].values()),0)
        self.assertEqual(lab.START,dict(east=2,west=2,default=2))

    def test_illegal_and_late(self):
        with patch.object(lab,"proposals",return_value=[lab.Patch("clock",5),lab.Patch("east",4)]):
            r = lab.trial("bay","plain","successor")
            self.assertEqual(r["attempts"][0]["reason"],"illegal")
            self.assertEqual((r["cost"],r["unused"]), (30,2))
            self.assertEqual(r["selected"],dict(key="east",minutes=4))
        with patch.object(lab,"proposals",return_value=lab.MENU[:5]), self.assertRaisesRegex(ValueError,"Late"):
            lab.trial("bay","plain","successor")

    def test_log_integrity(self):
        for change in [lambda x:x.__setitem__(1,x[0]),
                       lambda x:x[2]["context"].update(future=True),
                       lambda x:x[2]["attempts"].pop(),
                       lambda x:x[2]["attempts"].append(x[2]["attempts"][0]),
                       lambda x:x[2]["attempts"][0].update(reason="unearned"),
                       lambda x:x[2].update(evaluator="changed"),
                       lambda x:x[2].update(cost=0),
                       lambda x:x[2]["grades"]["fresh"][0].update(truth="edited")]:
            log = lab.run()
            change(log)
            with self.assertRaises(ValueError):
                lab.recount(log)


class Lift(unittest.TestCase):
    def test_discriminating_probe(self):
        self.assertEqual([lab.probe(t,2,2,False) for t in lab.TARGETS],[True,True])
        self.assertEqual([lab.probe(t,2,2) for t in lab.TARGETS],[True,False])
        data = lab.lift_run()
        with patch.object(lab,"lift_actions",side_effect=AssertionError),patch.object(lab,"solve",side_effect=AssertionError):
            self.assertEqual(lab.lift_recount(data),54)
        rows = data["rows"]
        self.assertEqual([rows[i]["selected"] for i in (6,15)],[4,3])
        for i in (6,15):
            self.assertEqual((rows[i]["passes"],rows[i]["cost"]),(5,4))
            self.assertEqual(rows[i]["passes"],rows[i-1]["passes"])
            self.assertLess(rows[i+2]["passes"],rows[i]["passes"])
        self.assertTrue(all(r["invalid"] for r in rows[-18:]))
        self.assertTrue(rows[33]["lost"])

    def test_public_recount(self):
        for mutate in (lambda r:r.update(start=4),lambda r:r["actions"].pop(),
                       lambda r:r.update(hidden=True),lambda r:r["old"].pop(),
                       lambda r:r["actions"][0].pop()):
            data = lab.lift_run()
            mutate(data["rows"][6])
            with self.assertRaises(ValueError):
                lab.lift_recount(data)
        data = lab.lift_run()
        data["rows"][1]=lab.lift_grade("normal","plain","hand",[["try",4,[False,True],3]])
        lab.lift_recount(data,fixed=False)
        with self.assertRaises(ValueError):
            lab.lift_recount(data)
