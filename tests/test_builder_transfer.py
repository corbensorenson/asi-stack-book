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



class ScriptedOnly(unittest.TestCase):
    def test_mock_costs_and_denominator(self):
        import copy
        from unittest.mock import patch
        import sys
        with patch.dict(sys.modules), patch.object(sys,"path",sys.path.copy()):
            agent=load("mock_agent")
        record=agent.verify()
        self.assertEqual([record[k] for k in ("assigned","attempts","retries")],[24,25,1])
        self.assertEqual(record["accounted"],dict(seconds=5070,calls=73,tokens=31200,bytes=61325))
        self.assertEqual(record["grades"]["missing"],2)
        self.assertEqual(record["grades"]["false_hold"],2)
        self.assertIn(["lamp","book","edition_change"],record["failures"])
        journal=list(agent.fixture())
        with self.assertRaisesRegex(ValueError,"Missing assignment"):
            agent.reconstruct(journal[:-1])
        invalid=copy.deepcopy(journal)
        invalid[-1]["charges"]["project"]=0
        with self.assertRaisesRegex(ValueError,"charge"):
            agent.reconstruct(invalid)
        with self.assertRaisesRegex(ValueError,"retry"):
            agent.reconstruct(journal+[dict(journal[-1],attempt=2)])
        wrong=copy.deepcopy(journal)
        next(r for r in wrong[1:] if r["attempt"]==2)["seconds"]=880
        with self.assertRaisesRegex(ValueError,"Over allocation"):
            agent.reconstruct(wrong)

    def test_erasure_and_missing_follow_up(self):
        from unittest.mock import patch
        import sys
        with patch.dict(sys.modules), patch.object(sys,"path",sys.path.copy()):
            reader=load("mock_reader")
        self.assertEqual(reader.rehearse(),dict(allocated=4,withdrawn=1,initial=3,
                         navigation_issue=1,followed=2,joint=1,confident_error=1,missed=1))
        self.assertEqual(reader.count([dict(reader.visit("correct"),hours=49)],1)["missed"],1)
        with self.assertRaisesRegex(ValueError,"Consent"):
            reader.count([dict(reader.visit("correct"),retain=False)],1)
        allowed=[reader.visit("correct"),reader.visit("confident_error")]*10
        counts=reader.count(allowed,20)
        self.assertEqual(reader.releasable(True,allowed,counts),dict(allocated=20,joint=10))
        self.assertIsNone(reader.releasable(False,allowed,counts))
        self.assertIsNone(reader.releasable(True,allowed[:-1],counts))
        self.assertIsNone(reader.releasable(True,allowed,dict(counts,joint=11)))
        self.assertIsNone(reader.releasable(True,[dict(allowed[0],aggregate=False)]+allowed[1:],counts))

    def test_no_inference_from_synthetic_checks(self):
        from unittest.mock import patch
        import sys
        with patch.dict(sys.modules), patch.object(sys,"path",sys.path.copy()):
            decision=load("readiness")
        records=json.loads((BASE/"admission.json").read_bytes())
        summary=decision.review(records)
        for pop in ("agents","humans"):
            self.assertEqual(summary[pop]["outcome"],"unmeasured")
            self.assertEqual(summary[pop]["decision"],"pending")
            self.assertFalse(summary[pop]["adoption"])
            self.assertEqual(len(summary[pop]["synthetic"]),12)
            with self.assertRaisesRegex(ValueError,"real outcomes"):
                decision.review(records|{pop:dict(records[pop],observations=[])})
            with self.assertRaisesRegex(ValueError,"prerequisites"):
                decision.review(records|{pop:dict(records[pop],checks=[])})
