"""No model calls. Verify what the supervised signal can identify and what it cannot."""
from itertools import permutations
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[1]/"experiments/last_shift"
with patch.dict(sys.modules), patch.object(sys, "path", [str(BASE), *sys.path]):
    for name in ("cases","world","policies","judge","receiver","service","packet","practice_desk",
                 "schedule","learn_key","handoff_lab","field_split"):
        sys.modules.pop(name,None)
    import notices, practice_desk as desk, handoff_lab as lab, learn_key as key, field_split, policies


def fit(config=key.PAIR, law="12", version="v1", budget=3):
    return key.fit(config,key.instructor(law).__getitem__,budget,version)


class Identification(unittest.TestCase):
    def test_reproduces_legacy_in_and_out_of_class(self):
        for k in key.KEYS:
            old = policies.learn(key.instructor(k).__getitem__)
            model = fit(law=k)
            self.assertEqual(model["state"]["keys"], ["".join(str(i+1) for i in old["selected"])])
            self.assertEqual(len(k)==2,key.predict_all(model,key.instructor(k))["correct"]==8)
        self.assertEqual(field_split.transcript_limit(), 4)
        for order in permutations([1,2,3]):
            for law in key.KEYS:
                model = fit(key.WIDE | {"order":list(order)},law)
                self.assertEqual(model["state"]["keys"], [law])
        possible = fit(key.WIDE, "123", budget=2)["state"]
        self.assertEqual(possible["keys"], ["13","123"])
        self.assertIsNone(key.prediction(possible,(0,1,0)))
        self.assertFalse(key.prediction(possible,(1,1,0)))
        self.assertEqual(len(fit(key.WIDE,budget=0)["state"]["keys"]),7)
        self.assertEqual(field_split.interaction(),dict(before={"keys":["1"]},
                         counterexample=(0,1,1),after={"keys":[]}))
        for label in (True,False):
            with self.assertRaises(ValueError):
                key.infer(key.WIDE, [((1,0,0),True),((1,0,0),label)])
        with self.assertRaises(ValueError):
            key.instructor("unknown")
        with self.assertRaises(ValueError):
            key.fit(key.WIDE, lambda _:True,3,"v1",lambda c,d,b:((0,0,1),0))

    def test_full_budget_and_document_split(self):
        records = list(key.panel(key.PAIR))
        for name, scores in {"table":(21,0,35,21), "pair":(49,7,0,11), "wide":(56,0,0,20),
                             "membership":(56,0,0,21), "wide adaptive":(56,0,0,20)}.items():
            rows = [r for r in records if r["method"]==name and r["law"] in key.KEYS and r["budget"]==3]
            self.assertEqual(tuple(sum(r[k] for r in rows) for k in ("correct","wrong","held"))+
                             (sum(r["model"]["labels"] for r in rows),), scores)
        shifted = list(field_split.documents(key.WIDE))
        samples = {k:{r["group"] for r in shifted if r["split"]==k}
                   for k in ("renamed control","new combination")}
        self.assertFalse(set.intersection(*samples.values()))
        self.assertEqual(set.union(*samples.values()), set(key.MASKS))
        self.assertEqual([r["group"] for r in shifted if r["prediction"]!=r["correct_answer"]],
                         [(0,0,1),(0,1,0)])

    def test_hold_cost_is_independent_of_learner_representation(self):
        table = key.METHODS["table"]
        truth = key.instructor("123")
        blank = key.predict_all(fit(table, "123", budget=0), truth)
        # All nonempty keys accept 000 and reject 111, even before a query.
        self.assertEqual((blank["held"], blank["avoidable_holds"]), (8, 2))
        known = key.predict_all(fit(table, "123"), truth)
        self.assertEqual((known["held"], known["avoidable_holds"]), (5, 5))
        self.assertEqual(known["compatible_keys"], ["123"])
        ambiguous = key.predict_all(fit(key.WIDE, "123", budget=2), truth)
        self.assertEqual((ambiguous["held"], ambiguous["avoidable_holds"]), (1, 0))
        exception = key.predict_all(fit(table, "exception"), key.instructor("exception"))
        self.assertIsNone(exception["avoidable_holds"])

    def test_withdrawal_and_version_change(self):
        model = fit()
        runs = [lab.workload(model,k) for k in ("ordinary","cold","refresh","stale","warm")]
        self.assertEqual([(r["correct"],r["priced"]) for r in runs], [(3,17),(3,21),(3,20),(2,15),(2,15)])
        self.assertTrue(runs[3]["rows"][2]["blocked"])
        self.assertEqual(runs[4]["rows"][2]["avoidable_hold"],1)
        trials = [lab.withdrawal(model,k) for k in
                  ("none","inference","artifact","source","fallback","inference+fallback")]
        self.assertEqual(len({r["old_intent"] for r in trials}),1)
        self.assertEqual([[a["correct"] for a in r["rows"]] for r in trials],
                         [[1,1,0],[1,1,0],[1,1,0],[1,0,0],[0,1,0],[0,0,0]])
        self.assertTrue(all(r["old_confirmed"]==r["old_effects"]==1 and r["remaining"]>=0 for r in trials))
        self.assertTrue(lab.withdrawal(model, staff=12)["rows"][-1]["late"])

    def test_cold_load_and_single_intervention(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"state.json"
            key.save(path,fit())
            output = subprocess.check_output([sys.executable,"-ISB", BASE/"handoff_lab.py",path,"--json"])
            self.assertEqual(json.loads(output)["runs"][0]["correct"],3)
            raw = json.loads(path.read_bytes())
            raw["model"]["state"]["keys"] = ["23"]
            path.write_text(json.dumps(raw))
            with self.assertRaisesRegex(ValueError,"Damaged"):
                key.load(path)
            raw["sha256"] = key.fingerprint(raw["model"])
            path.write_text(json.dumps(raw))
            with self.assertRaisesRegex(ValueError,"disagrees"):
                key.load(path)
        old, fresh = (lab.decide("LS-06",lab.use(fit(key.WIDE,k,"v2"))) for k in ("12","23"))
        self.assertEqual((old["moves"],fresh["moves"]),(["R"],["K"]))
        self.assertEqual((old["effects"],fresh["effects"]),(0,1))

    def test_download_runs_without_repository(self):
        from zipfile import ZipFile
        with tempfile.TemporaryDirectory() as folder, ZipFile(BASE/"desk.zip") as archive:
            archive.extractall(folder)
            def run(*args):
                return subprocess.check_output([sys.executable, "-ISB", *args], cwd=folder, text=True, timeout=10)
            result = run("learn_key.py","learner.json","--law","12","--save","start.json")
            self.assertIn("pair correct 49 wrong 7", result)
            self.assertIn("wide correct 56 wrong 0", result)
            self.assertIn("changed roles 6 of 8",run("field_split.py"))
            self.assertIn("refresh confirmed 3 labels 3 price 20",run("handoff_lab.py","start.json"))


class CustomLearner(unittest.TestCase):
    def test_query_replay_and_cost(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"choices.json"
            choose = lambda c,d,n: (None, 3) if d else ((1,1,0), 2)
            model = key.fit(key.WIDE,key.instructor("12").__getitem__,3,"v1",choose)
            self.assertEqual((model["labels"],model["fit_units"]),(1,12))
            key.save(path,model)
            self.assertEqual(key.load(path),model)
            for changes in ([], model["choices"]*2, [dict(mask=[1,0,0], work=2)]):
                bad = Path(folder)/str(len(changes))
                key.save(bad,model | {"choices":changes})
                with self.assertRaises(ValueError):
                    key.load(bad)
            with self.assertRaises(ValueError):
                key.freeze(model, lambda *_: 1)
        for cost in (-1,False,0.0,float("nan"),"1"):
            with self.assertRaisesRegex(ValueError,"nonnegative"):
                key.fit(key.WIDE,lambda x:self.fail("unpaid read"),1,"v1",lambda *_:((1,1,0),cost))

    def test_malformed_query_and_state(self):
        for request in (4,"100",(1,False,0),[0,1,0],(0,1)):
            with self.assertRaisesRegex(ValueError,"Invalid or repeated"):
                key.fit(key.WIDE,lambda m:self.fail("unpaid read"),1,"v1",lambda *_:(request,0))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"learner.json"
            for obj in ({},None,{"model":None,"sha256":None}):
                path.write_text(json.dumps(obj))
                with self.assertRaisesRegex(ValueError,"Malformed"):
                    key.load(path)
            path.unlink()
            key.save(path,fit() | {"lineage":[{}]})
            with self.assertRaisesRegex(ValueError,"disagrees"):
                key.load(path)

    def test_participant_export_without_code(self):
        from zipfile import ZipFile
        with tempfile.TemporaryDirectory() as folder, ZipFile(BASE/"desk.zip") as archive:
            archive.extractall(folder)
            def run(*args):
                return subprocess.check_output([sys.executable,"-ISB",*args],cwd=folder,text=True)
            result = run("my_strategy.py","state.json")
            self.assertIn("right 6 wrong 0 held 2",result)
            (Path(folder)/"my_strategy.py").unlink()
            self.assertIn("warm confirmed",run("handoff_lab.py","state.json"))
            model = key.load(Path(folder)/"state.json")
            self.assertEqual(key.predict_all(model,key.instructor("12"))["held"],2)


class NoticeService(unittest.TestCase):
    def test_cold_restart_and_edits(self):
        from zipfile import ZipFile
        with tempfile.TemporaryDirectory() as folder, ZipFile(BASE/"desk.zip") as archive:
            archive.extractall(folder)
            def command(*args):
                return subprocess.check_output([sys.executable,"-ISB","notices.py","run",*args],cwd=folder)
            command("--prepare")
            def scores():
                rows = {r["mode"]:r for r in json.loads(command("--json"))}
                for r in rows.values():
                    self.assertEqual(sum(r[k] for k in ("right","wrong","necessary hold","miss")),5)
                    self.assertEqual(r["units"],r["labels"]+(0 if r["mode"]=="stale" else 4)+
                                     sum(x["reads"]+x["checks"] for x in r["rows"]))
                return rows
            rows = scores()
            self.assertEqual([r["right"] for r in rows.values()],[4,4,1,1,1,1,4,2,0])
            self.assertEqual(rows["unchecked"]["wrong"],3)
            self.assertEqual(rows["learned"]["units"]-rows["ordinary"]["units"],3)
            self.assertEqual([a["revision"] for a in rows["learned"]["rows"][0]["attempts"]],[3,2])
            self.assertEqual(rows["withdraw"]["rows"][-1]["answer"][0],2)
            path = Path(folder)/"revisions.csv"
            path.write_text(path.read_text().replace("45 days","99 days"))
            self.assertEqual(scores()["learned"]["miss"],2)


class Investigations(unittest.TestCase):
    def test_recount_and_controls(self):
        from zipfile import ZipFile
        with tempfile.TemporaryDirectory() as folder, ZipFile(BASE/"desk.zip") as archive:
            archive.extractall(folder)
            def run(*args):
                return subprocess.run([sys.executable,"-ISB",*args],cwd=folder,
                                      capture_output=True,text=True,timeout=10)
            path = Path(folder)/"run.json"
            raw = run("investigate.py","--json")
            self.assertEqual(raw.returncode,0,raw.stderr)
            path.write_text(raw.stdout)
            check = run("check_investigation.py",path)
            self.assertEqual(check.returncode,0,check.stderr)
            self.assertIn("catalog transfer 4 1 17",check.stdout)
            self.assertIn("catalog search 3 0 27",check.stdout)
            self.assertIn("scale 2 True 1 4 1 16",check.stdout)
            self.assertIn("scale 2 True 2 4 3 20",check.stdout)
            self.assertEqual(run("investigate.py","--recount",path).stdout,run("investigate.py").stdout)
            for which,field in (("waves","unmet"),("scale","sent"),("edits","selected")):
                data = json.loads(raw.stdout)
                item = data[which][0]
                if "rows" in item:
                    item = item["rows"][0]
                item[field] = "different"
                path.write_text(json.dumps(data))
                rejection=run("check_investigation.py",path)
                self.assertNotEqual(rejection.returncode,0)
                self.assertEqual(rejection.stdout,"")
                self.assertNotEqual(run("investigate.py","--recount",path).returncode,0)

    def test_previously_accepted_score_substitutions(self):
        from zipfile import ZipFile
        with tempfile.TemporaryDirectory() as folder, ZipFile(BASE/"desk.zip") as archive:
            archive.extractall(folder)
            raw = subprocess.check_output([sys.executable,"-ISB","investigate.py","--json"],cwd=folder)
            for change in ("erase loss","omit attempt","remove review","inject current answer"):
                log = json.loads(raw)
                if change=="erase loss":
                    log["edits"][5]["old"][2] = None
                elif change=="omit attempt":
                    log["edits"][3]["attempts"].pop(0)
                elif change=="remove review":
                    log["waves"][0]["rows"][0]["checked"] = False
                else:
                    value = [2,"Return orders within 45 days."]
                    log["scale"][0]["rows"][0].update(pool=[value],checks=[2],sent=value)
                path = Path(folder)/"run.json"
                path.write_text(json.dumps(log))
                for cmd in (["check_investigation.py"],["investigate.py","--recount"]):
                    result = subprocess.run([sys.executable,"-ISB",*cmd,path],cwd=folder,
                                            capture_output=True,timeout=10)
                    self.assertNotEqual(result.returncode,0,change)
                    self.assertEqual(result.stdout,b"",change)


class Interventions(unittest.TestCase):
    def test_removed_means_removed(self):
        for v in ("v1","v2"):
            for law in key.KEYS:
                model = fit(key.WIDE,law,v)
                trials = [lab.withdrawal(model,k,14) for k in
                          ("none","inference","artifact","source","fallback","inference+fallback")]
                self.assertEqual(len({t["old_intent"] for t in trials}),1)
                for trial in trials:
                    self.assertEqual((trial["old_confirmed"],trial["old_effects"]),(1,1))
                    self.assertEqual([r["case"] for r in trial["rows"]],["LS-06","LS-10","LS-23"])
                for r in trials[3]["rows"]:
                    self.assertEqual((r["access"]["asks"],r["access"]["facts"]),(0,0))
                    self.assertEqual(r["access"]["effects"],r["effects"])
                    self.assertNotIn("ask",r["moves"])
                self.assertEqual(trials[3]["rows"][1]["correct"],0)
        trial = lab.assigned("LS-10/ordinary", True)
        with self.assertRaises(desk.Invalid):
            desk.play(trial, lambda d: desk.Move(d.observation,"ask"))
        rows = trials[3]["rows"][1]["trace"]
        with self.assertRaises(ValueError):
            desk.removal_counts(rows+[dict(event="observation",data=dict(permitted=True))])
        self.assertEqual(lab.withdrawal(fit(),"source",10)["rows"][-1]["remaining"],4)
        self.assertEqual(lab.withdrawal(fit(),"source",11)["rows"][-1]["staff"],5)
        self.assertEqual([lab.decide("LS-05",lab.use(fit(key.WIDE,k)))["moves"]
                          for k in ("12","13","23")],[["R"],["H"],["H"]])

    def test_selected(self):
        with tempfile.TemporaryDirectory() as root:
            cfg = Path(root)/"wide.json"
            cfg.write_text(json.dumps(key.WIDE))
            cmd = [sys.executable,"-ISB",BASE/"learn_key.py",cfg]
            self.assertEqual(len(json.loads(subprocess.check_output(cmd+["--json"]))),224)
            for n in range(4):
                path = Path(root)/str(n)
                args = cmd+["--version","v2","--budget",str(n),"--law","123","--mode","single"]
                run = json.loads(subprocess.check_output(args+["--json","--save",path]))
                self.assertEqual(run,json.loads(subprocess.check_output(args).splitlines()[1]))
                self.assertEqual(key.load(path),run["model"])
                self.assertEqual(run["model"]["budget"],n)
                g = run["evaluator"]
                if n==2:
                    self.assertEqual(run["model"]["state"]["keys"],["13","123"])
                    self.assertEqual((g["correct"],g["held"],g["first_miss"]),(7,1,dict(mask="010",kind="hold")))
                if n==3:
                    self.assertEqual(g["correct"],8)
                for flags in (["--save",path],["--mode","panel"]):
                    self.assertNotEqual(subprocess.run(args+flags,capture_output=True).returncode,0)

    def test_planner_and_role(self):
        with tempfile.TemporaryDirectory() as root:
            dest = Path(root)/"service"
            notices.prepare(dest)
            with patch.object(notices,"plan",wraps=notices.plan) as spy:
                self.assertEqual(notices.evaluate(dest,"no fallback")["units"],24)
                self.assertEqual(spy.call_count,2)
            for mode,units in (("ordinary",46),("learned",49)):
                self.assertEqual(sum(notices.evaluate(dest,mode)["service_units"].values()),units)
            for task,v in (("rail","v1"),("notice","v2"),("notice","v1")):
                path = dest/"rule.json"
                path.unlink()
                key.save(path,key.fit(key.WIDE,key.instructor("12").__getitem__,3,v,task=task))
                if task=="notice" and v=="v1":
                    self.assertEqual(notices.evaluate(dest,"learned")["right"],1)
                else:
                    with self.assertRaises(ValueError):
                        notices.evaluate(dest,"learned")
