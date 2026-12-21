"""A different answer may be valid. A different bill for the same work may not."""
from copy import deepcopy
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/"experiments/last_shift"
with patch.dict(sys.modules), patch.object(sys,"path",[str(BASE),*sys.path]):
    for name in ("cases","learn_key","notices","notice_game","notice_check","notice_fit","investigate"):
        sys.modules.pop(name,None)
    import paid_question as paid, notice_game as game, notice_fit as fit, notice_check as checker, investigate


class Notice(unittest.TestCase):
    def test_published(self):
        for w,m,c in product(range(1,4),(True,False),(1,2)):
            run = game.result(game.settings(width=w,current=m,checks=c))
            checker.verify(run)
            for a,b in zip(run["run"]["rows"],investigate.scale(w,m,c)["rows"],strict=True):
                self.assertEqual((a["pool"],[x[1] for x in a["checks"]],a["sent"]),
                                 ([x[0] for x in b["pool"]],b["checks"],b["sent"]))
        self.assertEqual([r[1:5] for r in game.panel()],
                         [[2,20,2,20],[2,20,2,20],[3,20,4,16],[3,20,4,18],[4,20,4,20],[4,18,3,20],
                          [2,20,2,20],[2,20,2,20],[3,20,4,18],[4,20,4,20],[4,18,3,20],[4,16,3,20]])
        for world,order in product(game.WORLDS,("newest","reverse")):
            checker.verify(game.result(game.settings(world,order)))
        newest,reverse = [game.play(game.settings(order=x)) for x in ("newest","reverse")]
        self.assertEqual([[x["left"] for x in r["rows"]] for r in (newest,reverse)],
                         [[14,10,4,4,0],[16,10,6,6,2]])
        early = game.play(game.settings(early=True))
        self.assertEqual((early["spent"],early["delivered"],early["rows"][3]["disposition"]),(20,3,"miss"))

    def test_inert_moves(self):
        def policy(view):
            self.assertEqual(set(view),set(game.INPUTS))
            return [view["observation"],0]
        run = game.result(game.settings(order="custom"),policy)
        checker.verify(run)
        self.assertEqual(run["run"]["delivered"],0)
        for wrong in (lambda d:["old",2],lambda d:[d["observation"],4],lambda d:[d["observation"],3]):
            with self.assertRaises(ValueError):
                game.result(game.settings(order="custom"),wrong)
        offline = game.result(game.settings(source=False,order="custom"),lambda _:self.fail())
        self.assertFalse(offline["run"]["actions"])
        checker.verify(offline)
        with patch.object(game.notices,"corpus",return_value=game.notices.corpus()*2),self.assertRaises(ValueError):
            game.assignment("122")

    def test_tamper(self):
        s = game.settings(order="reverse")
        run = game.result(s)
        for key,value in [("id","n1-2"),("sent",[2,"Retours sous 21 jours."]),("sent",[2,"99 days"]),
                          ("proposed",20),("checks",[]),("source",False),("left",17),("pool",[2,2])]:
            altered = deepcopy(run)
            altered["run"]["rows"][0][key]=value
            with self.assertRaises(ValueError):
                checker.verify(altered,s)
        for change in (dict(exercise="notice/0"),dict(settings=s|dict(world="132")),
                       dict(baseline=run["run"]),dict(settings=s|dict(order="newest")),
                       dict(run=run["run"]|dict(rows=run["run"]["rows"][:-1]))):
            with self.assertRaises(ValueError):
                checker.verify(run|change,s)

    def test_first_update_and_transfer(self):
        model = fit.fit()
        self.assertEqual(model["paid"][0]["after"],[1/3,2/3])
        self.assertEqual([fit.fit(x)["bill"]["labels"] for x in ("passive","explore","query")],[4]*3)
        self.assertIsNone(fit.fit("passive")["paid"][0]["labels"][1])
        panel = {(x["world"],x["method"]):x for x in fit.compare()}
        self.assertEqual([panel["122",m]["delivered"] for m in
                          ("full","supplied","cold","shuffled","blind","publisher")],[4,4,3,3,3,3])
        self.assertEqual(panel["132","full"]["spent"],20)
        for loss in ("source","inference","file","fallback","both"):
            row = fit.recover(["propose","check","send"],model,loss)[-1]
            self.assertEqual(bool(row["sent"]),loss=="fallback")
        denied = fit.recover(["propose"]+["check"]*4,model)[-1]
        self.assertEqual((denied["left"],denied["reason"],denied["duty"]),(4,"denied","send approved text"))
        for world in ("112","122"):
            run = game.result(game.settings(world,"custom"),fit.chooser(fit.fit("passive")))
            self.assertEqual(run["run"]["actions"][0][1],2)
            self.assertEqual(bool(run["run"]["rows"][0]["sent"]),world=="122")

    def test_restart(self):
        with tempfile.TemporaryDirectory(prefix="desk kit ") as folder:
            path = Path(folder)/"order.json"
            cmd = [sys.executable,"-ISB",BASE/"notice_fit.py"]
            subprocess.check_call(cmd+["--save",path])
            steps = ["propose","check","change","send","check","check","send","send","lookup"]
            whole = json.loads(subprocess.check_output(cmd+["--resume",path,"--next",*steps]))
            self.assertEqual(whole[3]["reason"],"denied")
            self.assertEqual(whole[7]["reason"],"denied")
            self.assertEqual(whole[-1]["receipt"],[2,3])
            for n in (1,2,3,7):
                history = path.with_suffix(".log")
                history.write_text(json.dumps(whole[:n]))
                resumed = subprocess.check_output(cmd+["--resume",path,"--history",history,"--next",*steps[n:]])
                self.assertEqual(json.loads(resumed),whole)
            with patch.object(fit,"TRAIN",None), patch.object(fit,"fit",side_effect=AssertionError):
                self.assertEqual(fit.load(path)["mode"],"full")
            history.write_text(json.dumps(whole[:1]))
            missing = json.loads(subprocess.check_output(cmd+["--resume",path,"--history",history,
                "--loss","source","--next","check","send"]))
            self.assertFalse(missing[-1]["sent"])
            history.write_text(json.dumps(missing))
            resumed = json.loads(subprocess.check_output(cmd+["--resume",path,"--history",history,
                "--next","check","send","lookup","send"]))
            self.assertEqual(resumed[-1]["receipt"],[1,2])
            self.assertEqual(resumed[-1]["reason"],"denied")
            lost = json.loads(subprocess.check_output(cmd+["--resume",path.with_suffix(".absent"),
                "--loss","file","--next","propose"]))
            self.assertEqual(lost[-1]["chosen"],3)
            for corrupt in (dict(task="other"),dict(role="v2"),dict(counts={})):
                path.write_text(json.dumps(fit.fit()|corrupt))
                with self.assertRaises(ValueError):
                    fit.load(path)

class Assignment(unittest.TestCase):
    def test_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            file=Path(tmp)/"run.json"
            cmd=[sys.executable,"-ISB",BASE/"notice_game.py"]
            subprocess.check_output(cmd+["--world","132","--save",file])
            ok=cmd+["--verify",file]
            self.assertIn(b"Self-contained replay",subprocess.check_output(ok))
            self.assertEqual(json.loads(subprocess.check_output(ok+["--json","--world","132"]))["result"]["settings"]["order"],"reverse")
            for flag in ("--world 122","--order newest","--baseline reverse","--offline","--early",
                         "--width 1","--checks 1","--originals","--revision stale","--exercise notice/1","--exercise notice/7"):
                r=subprocess.run(ok+flag.split(),capture_output=True)
                self.assertNotEqual(r.returncode,0,flag)
                self.assertFalse(r.stdout)
            for args in (["--save",Path(tmp)/"out"],["--learner",file],["--choices",file],["--verify",file],["--world","122"]):
                self.assertNotEqual(subprocess.run(cmd+["--panel",*args],capture_output=True).returncode,0)
            self.assertFalse((Path(tmp)/"out").exists())
            self.assertEqual(json.loads(subprocess.check_output([*cmd[:2],BASE/"notice_fit.py","--fit","cold"]))["mode"],"cold")

    def test_history_not_hidden_truth(self):
        def run(first,world="112"):
            s=game.settings(world,"custom",3)
            item=game.result(s,lambda v:[v["observation"],first if len(v["choices"])==3 else v["choices"][-1]])
            checker.verify(item,s)
            return item
        x,y=run(2),run(3)
        self.assertEqual(x["run"]["actions"][0][0],run(2,"132")["run"]["actions"][0][0])
        self.assertNotEqual(x["run"]["actions"][1],y["run"]["actions"][1])
        x["run"]["actions"][1]=y["run"]["actions"][1]
        with self.assertRaises(ValueError):
            checker.verify(x)
        y["run"]["actions"].append(y["run"]["actions"][0])
        with self.assertRaises(ValueError):
            checker.verify(y)

class Acquisitions(unittest.TestCase):
    def test_paid_schedule(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"state"
            for mode in fit.MODES:
                original=fit.fit(mode)
                path.write_text(json.dumps(original))
                with patch.object(fit,"TRAIN",None),patch.object(fit,"fit",side_effect=AssertionError):
                    self.assertEqual(fit.load(path),original)
            original=fit.fit()
            for field,value in [("lineage",original["paid"][1]["lineage"]),("feature","answer"),
                                ("slot",2),("ranks",[2]),("cost",1),("labels",[True,False]),
                                ("mode","passive"),("role","other"),("task","unknown"),
                                ("actions",["newest"]),("bill",{}),("paid",[])]:
                with self.subTest(field=field):
                    trial=deepcopy(original)
                    (trial if field in trial else trial["paid"][0])[field]=value
                    trial.pop("checksum")
                    trial["checksum"]=fit.checksum(trial)
                    path.write_text(json.dumps(trial))
                    with self.assertRaises(ValueError):
                        fit.load(path)

    def test_late_amendment(self):
        model=fit.fit()
        events=["propose","check","send","change","send","lookup","send"]
        r=fit.recover(events,model)
        self.assertEqual(r[4]["reason"],"denied")
        self.assertEqual(r[-1]["receipt"],(1,2))
        self.assertEqual(r[-1]["correction"]["parent"],[1,2])
        self.assertEqual(r[-1]["duty"],"closed")
        self.assertIsNone(r[2]["correction"])
        self.assertIsNone(r[3]["approved"])
        self.assertEqual(fit.recover(["propose","check","send","lookup","change"],model)[-1]["correction"],r[-1]["correction"])
        for i in range(len(events)+1):
            for loss in ("source","file","inference","both","fallback"):
                replay=fit.recover([(e,"none") for e in events[:i]]+events[i:],model,loss)
                self.assertEqual(replay[:i],r[:i])
                if loss=="source":
                    self.assertTrue(all(x["left"]==y["left"] for x,y in zip(replay[i:],replay[i+1:]) if y["action"]=="check"))
                    if i<=2:
                        self.assertIsNone(replay[-1]["sent"])


class PaidLabels(unittest.TestCase):
    def test_evidence(self):
        from fractions import Fraction
        designs=list(paid.enumerate_designs())
        self.assertEqual(len({tuple(row[:2]) for row in designs}),384)
        for order,plan,first,left,right in designs:
            trial=paid.experiment(order,plan)
            distinct=next((i for i,(x,y) in enumerate(zip(order,plan),1) if x!="A" and y=="S"),None)
            self.assertEqual(first,distinct)
            if first is None:
                self.assertEqual((left,trial["evidence"]),(right,"insufficient evidence"))
                self.assertEqual(*[r["history"] for r in trial["runs"]])
            for j,run in enumerate(trial["runs"]):
                wins=[1,1]
                counts=[2,2]
                def values():
                    return [float(Fraction(w,n)) for w,n in zip(wins,counts)]
                for k,(x,y,h) in enumerate(zip(order,plan,run["history"],strict=True),1):
                    self.assertEqual(h["before"],values())
                    a=int(y=="S")
                    self.assertEqual((h["cost"],h["spent"],h["rank"]),(2,k*2,y))
                    self.assertIsNone(h["observed"][1-a])
                    success=int(x=="A" if not a else j==0 and x!="A")
                    self.assertEqual(h["observed"][a],success)
                    wins[a]+=success
                    counts[a]+=1
                    self.assertEqual(h["after"],values())
                    self.assertEqual(h["choice"],"S" if values()[1]>values()[0] else "N")
                self.assertEqual(h["choice"],(left,right)[j])
                for r in run["trials"]:
                    target={"Elm/poster/5":"S","Larch/sign/7":"N","Ash/screen/9":"-"}[r["case"]]
                    self.assertNotIn(r["case"],{e["lineage"] for e in run["history"]})
                    if r["method"]=="smoothed":
                        self.assertEqual(r["first"],h["choice"])
                    cost=4 if r["first"]==target or r["limit"]==1 else 6
                    self.assertEqual((r["spent"],r["cap"]),(cost,2*r["limit"]+2))
                    self.assertEqual(r["decision"],"required hold" if target=="-" else
                                     "deliver" if r["limit"]==2 or target==r["first"] else "miss")
                    self.assertEqual(r["acquisition"],8 if r["method"] in ("frequency","smoothed") else 0)
        self.assertEqual({tuple(r[3:]) for r in designs if r[1]=="NSNS"},{("S","N")})
        self.assertEqual(paid.experiment(plan="NNNN")["evidence"],"insufficient evidence")
        self.assertEqual(paid.experiment()["first_distinction"],2)
        with self.assertRaises(ValueError):
            paid.purchase("outside","AABC")

    def test_original_service(self):
        old=paid.original()
        self.assertEqual(old["matched"],576)
        self.assertEqual(old["outside"],["111","112","211","212"])
        for key,total,cost,setup in (("NNNN",37,232,0),("NNNR",38,236,0),("full",37,232,16)):
            self.assertEqual(old["totals"][key],dict(deliveries=total,service=cost,checks_once=setup))
