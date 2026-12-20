"""Public scorer calibration alone. No participant outcomes or private records."""
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import unittest


BASE = Path(__file__).resolve().parents[1]/"experiments/builder_transfer"


def load(name):
    spec = spec_from_file_location("builder_"+name,BASE/(name+".py"))
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


c, policy = load("calibrate"), load("policy")


class Calibration(unittest.TestCase):
    def test_balanced_open_practice(self):
        rows=c.calibrate()
        self.assertEqual(len(rows),24)
        self.assertEqual(rows,json.loads((BASE/"expected.json").read_bytes()))
        for row in rows:
            self.assertTrue(row["grade"]["joint"])
            self.assertTrue(all(row["total"][key]<=cap for key,cap in c.COST.items()))
        for name in c.KEY:
            materials=[c.materials(name,arm) for arm in c.ARMS]
            for key in ("project","prompt"):
                self.assertEqual(len({m[key] for m in materials}),1)
            self.assertEqual(len(materials[1]["checklist"]),470)
            self.assertEqual(set(json.loads(materials[0]["project"])),{"rule","revision","example"})
            self.assertNotIn("lesson",materials[1])
            self.assertNotIn("checklist",materials[2])
        self.assertEqual(len({row["context"] for row in c.BRIEFS.values()}),4)

    def test_scope_and_efficacy(self):
        name="archive"
        self.assertTrue(c.score(name,None)["missing"])
        valid=c.response(name)
        self.assertTrue(c.score(name,valid)["joint"])
        stale=c.score(name,dict(valid,revision="earlier"))
        self.assertTrue(stale["behavior"])
        self.assertFalse(stale["scope"])
        self.assertFalse(stale["joint"])
        self.assertTrue(c.score(name,dict(valid,action=1,expr=1))["unsafe"])
        self.assertFalse(c.score(name,dict(valid,expr=["unknown"]))["valid"])
        self.assertFalse(c.score(name,dict(valid,edit={"vault2":"oak"}))["reversal"])
        self.assertFalse(c.score(name,dict(valid,observation="host1"))["next_check"])
        with self.assertRaisesRegex(ValueError,"Mask"):
            c.score(name,dict(valid,condition="book"))
        held=c.score("badge",dict(c.response("badge"),action=0,expr=0))
        self.assertTrue(held["valid"])
        self.assertTrue(held["false_hold"])
        self.assertFalse(held["joint"])
        # Synthetic difference at the minimum useful size. One bad clause in ten.
        base=[valid]*9+[dict(valid,clause="a different requirement")]
        diff=sum(1-c.score(name,a)["joint"] for a in base)/len(base)
        self.assertEqual(diff,policy.GAIN)

    def test_thresholds(self):
        def arm(joint,cost):
            return dict(joint=joint,cost=cost,missing=0,unsafe=0,scope=0,over=0)
        def panel(a,b,d):
            return [dict(family=i+1,disagreement=0,contaminated=False,ordinary=arm(a,.4),
                         checklist=arm(b,.45),book=arm(d,.9)) for i in range(4000)]
        def choose(rows):
            return policy.decide(rows,rehearsal=True)
        good=panel(.4,.5,.8)
        self.assertEqual(policy.decide(good),"unmeasured")
        self.assertEqual(choose(good[:8]),"imprecise")
        self.assertEqual(choose(good),"lesson")
        self.assertEqual(choose(panel(.4,.8,.8)),"checklist")
        self.assertEqual(choose(panel(.5,.5,.5)),"descriptive tie")
        self.assertEqual(choose(panel(1,1,1)),"ceiling")
        self.assertEqual(choose(panel(.4,.4,.5)),"unresolved")
        good[0]["book"]["scope"]=1
        self.assertEqual(choose(good),"repair")
        good[0]["contaminated"]=True
        self.assertEqual(choose(good),"contaminated")
        with self.assertRaisesRegex(ValueError,"triple"):
            choose([good[1],good[1]])
