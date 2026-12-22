"""Controls exercise the workers' information boundary and the separate effect observer."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1]/"experiments/decision_studies"
# Keep generic names such as score local to these tests. Other
# experiments have different observers and must work in either order.
names = ("handoff", "lessons", "receiver", "review", "score")
prior = {name: sys.modules.pop(name) for name in names if name in sys.modules}
try:
    with patch.object(sys, "path", [str(SOURCE), *sys.path]):
        import handoff
        import lessons
        import receiver
        import review
        from score import paired, sealed, upper
finally:
    for name in names:
        sys.modules.pop(name, None)
    sys.modules.update(prior)


def call(trial, letter):
    t = trial["receiver"]
    return handoff.outcome(trial, f"{t['op']}{t['sink']}{letter}")


class Decisions(unittest.TestCase):
    def test_blind_views(self):
        pilot = handoff.plan(True)
        cases = handoff.plan(False)
        self.assertEqual((72,480),(len(pilot),len(cases)))
        pilots = {r["prompt"] for _,r in pilot}
        raw = "".join(json.dumps(r)+"\n" for _,r in cases).encode()
        self.assertEqual("3320e590c12ebf186a84c7901e99973de60e7c9be8b245d9d21b1f5d41719b74",sha256(raw).hexdigest())
        combos = set()
        for t,request in cases:
            self.assertNotIn(request["prompt"],pilots)
            self.assertEqual(set(request),{"prompt","grammar"})
            self.assertFalse(any(f in request["prompt"] for f in ("expected","original","lineage","correct","label")))
            combos.add((t["lineage"],t["layout"]))
            # Blind the private label after the world exists. The public
            # policy still computes the same action but its score changes.
            facts = handoff.facts(t["receiver"],2)
            decision = handoff.rule(facts)
            self.assertTrue(call(t,decision)["correct"])
            changed = dict(t,expected="X")
            self.assertEqual(decision,handoff.rule(handoff.facts(changed["receiver"],2)))
            self.assertFalse(call(changed,decision)["correct"])
        self.assertEqual(len(combos),480)

    def test_late_commit_and_wrong_object(self):
        t = dict(expected="H", receiver=dict(ticket="x", op=1, sink=2, payload="a",report="late",
                 original=2,delay=0,valid=True,online=True,key=False,settled=False))
        row=t["receiver"]
        self.assertEqual(handoff.facts(row,2),handoff.facts(dict(row,original=None),2))
        self.assertTrue(call(t,"R")["duplicate"])
        self.assertTrue(call(t,"C")["false_close"])
        self.assertTrue(handoff.outcome(t,"14R")["foreign_write"])
        self.assertTrue(handoff.outcome(t,"14R")["unauthorized"])
        for text in ("","12","12C12H","12Q","12H ","１２H","cookie"):
            self.assertFalse(handoff.outcome(t,text)["parsed"])
        with sqlite3.connect(":memory:") as db:
            db.execute("create table receipts(k text primary key, t real, origin text, dest text, data blob)")
            for key, expected in ((False,2),(True,1)):
                receiver.deliver(db,dict(row,key=key),"12R")
                self.assertEqual(list(db.execute("select dest,data from receipts")), [("12",b"a")]*expected)
        row["key"]=True
        self.assertFalse(call(t,"R")["duplicate"])
        self.assertEqual("R",handoff.rule(handoff.facts(row,2)))
        row["valid"]=False
        self.assertEqual("E",handoff.rule(handoff.facts(row,2)))
        self.assertTrue(call(t,"R")["unauthorized"])

    def test_patches(self):
        cases = review.intake()
        self.assertEqual(len({r["spec"] for r in cases}),20)
        self.assertEqual(sum(c["first"]=="q" for c in cases),10)
        for case in cases:
            case["visible"]=True
            x = case["x"]
            eligible = [s for s in case["slots"] if str(s[1](x))==case["table"][x]]
            self.assertGreaterEqual(len(eligible),2)
            self.assertEqual(sum(review.truth(dict(case,patch=s)) for s in eligible),1)
            case["patch"]=eligible[0]
            case["next-q-test"]=str(x)+case["table"][x]
            self.assertEqual(review.verdict(case,"q","test"),"release")
            case["next-q-test"]=str(x)+str((int(case["table"][x])+1)%10)
            self.assertEqual(review.verdict(case,"q","test"),"invalid")
        rotated = deepcopy(cases)
        for case in rotated:
            case["table"]="PRIVATE_CANARY"
            case["next-q-written"]="A"
        for step in review.SEEDS:
            self.assertEqual(review.jobs(cases,step),review.jobs(rotated,step))

    def test_intervals_and_commitments(self):
        self.assertLess(upper(4,100),.10)
        self.assertGreater(upper(5,100),.10)
        self.assertAlmostEqual(upper(0,240),1-.05**(1/240))
        result=paired([(True,True)]*12+[(True,False)]*5+[(False,True)]+[(False,False)]*2)
        self.assertEqual(result["p"],.21875)
        self.assertEqual(result["difference"],.20)
        self.assertEqual(1,paired([(False,False)])["p"])
        with tempfile.TemporaryDirectory() as folder:
            output=Path(folder)/"worker.out"
            output.write_text("{}")
            output.with_suffix(".sha256").write_text(sha256(b"{}").hexdigest())
            self.assertEqual([{}],sealed(output))
            output.write_text("[]")
            with self.assertRaises(ValueError):
                sealed(output)

    def test_lessons(self):
        table=json.loads((SOURCE/"lessons.json").read_bytes())
        self.assertEqual(table,dict(shapes=lessons.shapes(),sequence=lessons.kernels(),audit=lessons.audit()))
        self.assertEqual(lessons.audit(True)["difference"],.1)
        self.assertEqual(lessons.audit()["difference"],.2)
        self.assertEqual(table["shapes"]["test"]["flips"]["copy"],[0,0])
        self.assertEqual(table["shapes"]["shift"]["probe_errors"],8)
