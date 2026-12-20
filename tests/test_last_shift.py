"""The last shift is a deterministic exercise. No external system is contacted."""
from dataclasses import asdict, replace
from pathlib import Path
import json
import sys
import unittest
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parents[1]/"experiments/last_shift"
from unittest.mock import patch

# The downloadable kit uses flat names. Keep them local to this test module.
with patch.dict(sys.modules), patch.object(sys, "path", [str(BASE), *sys.path]):
    for name in ['cases', 'world', 'policies', 'judge', 'receiver', 'service', 'packet']:
        sys.modules.pop(name, None)
    import cases, world, policies, judge, receiver, service, packet


class Reference(unittest.TestCase):
    def test_no_future_view(self):
        a = cases.roster()["LS-11"]
        b = replace(a, required="K", extra="running", family="changed")
        before = cases.view(a)
        self.assertEqual(before, cases.view(b))
        for field in ("required", "family", "case", "extra", "expect", "incident"):
            with self.assertRaises(AttributeError):
                getattr(before, field)
        self.assertEqual(policies.decide(before, 0, (0, 1)).action, "H")
        for s in (a, b):
            for source in ("default", "echo"):
                evidence = cases.inspect_source(s, before, 2, source)
                full = replace(before, notices=before.notices+(evidence,))
                proposal = policies.decide(full, 2, (0, 1))
                self.assertEqual(proposal.action, s.required if source == "default" else "H")
                self.assertFalse(policies.admissible(full, 2, replace(proposal, action="!")))
                self.assertFalse(policies.admissible(full, 2, replace(proposal, version="bad")))
                self.assertEqual(policies.decide(full, 6, (0, 1)).action, "H")

    def test_order_and_false_success(self):
        with TemporaryDirectory() as d:
            journal = world.Journal(Path(d)/"journal")
            journal.add(0, "sender", "intent", operation="op-7")
            journal.add(1, "sender", "send", operation="op-7")
            journal.add(2, "sender", "answer", operation="op-7", status="accepted")
            with self.assertRaisesRegex(ValueError, "Missing rider"):
                journal.add(2, "sender", "close")
            journal.add(3, "clerk", "duty", **world.duty(3,"receipt","ask rider",9))
            label = judge.endpoint(cases.roster()["LS-07"], journal.rows)
            self.assertEqual((label["confirmed"], label["effects"]), (0, 0))
            self.assertEqual(world.recover(list(map(json.loads, journal.target.read_text().splitlines()))),
                             journal.state)
            with self.assertRaises(ValueError):
                world.recover(journal.rows[1:])

    def test_first_action(self):
        s = cases.roster()["LS-01"]
        public = cases.view(s)
        action = policies.decide(public, 0, policies.LAW[public.version])
        self.assertTrue(policies.admissible(public, 0, action))
        self.assertEqual(action.action, "K")
        self.assertEqual(policies.decide(cases.view(cases.roster()["LS-04"]), 0, (0,1)).missing,
                         "current matching notice")
        log = world.Journal()
        log.add(2, "sender", "intent", operation="op-1")
        log.add(2, "sender", "send", operation="op-1")
        log.add(2, "receiver", "commit", payload="K", effect="e1")
        log.add(2, "sender", "answer", operation="op-1", status="accepted")
        log.add(3, "passenger", "rider", effect="e1")
        log.add(3, "clerk", "close")
        self.assertEqual(judge.endpoint(s, log.rows)["confirmed"], 1)
        log.rows[-2]["tick"] = log.rows[-1]["tick"] = 4
        late = judge.endpoint(s, log.rows)
        self.assertEqual((late["late"], late["confirmed"]), (1, 0))


import subprocess
from concurrent.futures import ThreadPoolExecutor


class Delivery(unittest.TestCase):
    def setUp(self):
        self.write = receiver.Grant("clerk","write","x",4,6)
        self.read = receiver.Grant("relief","status","x",4,12)
        self.grants = [self.write, self.read]
        self.req = receiver.request("op-7","x","R",self.write)
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/"one seat.db"

    def stores(self):
        yield receiver.Memory(self.grants)
        yield receiver.SQLite(self.path, self.grants)

    def test_restart(self):
        from textwrap import dedent
        target = Path(self.tmp.name)/"intent.json"
        target.write_text(json.dumps(asdict(self.req)))
        program = dedent("""
            import sys, os, json
            sys.path.insert(0,sys.argv[1])
            from receiver import Request, Grant, SQLite
            w = Grant("clerk","write","x",4,6)
            r = Grant("relief","status","x",4,12)
            db = SQLite(sys.argv[2], [w, r])
            with open(sys.argv[3]) as f:
                op = Request(**json.load(f))
            db.submit(op,w,4)
            os._exit(77)
        """)
        child = subprocess.run([sys.executable, "-ISB", "-c", program, str(BASE), str(self.path), str(target)])
        self.assertEqual(child.returncode,77)
        db = receiver.SQLite(self.path, self.grants)
        receipt = db.status(receiver.Request(**json.loads(target.read_text())), self.read,7)
        self.assertEqual((receipt["status"], receipt["revision"]), ("accepted",5))
        self.assertEqual(db.submit(self.req,self.write,7)["status"],"unauthorized")
        self.assertEqual(db.status(self.req,self.read,8),receipt)
        with self.assertRaisesRegex(ValueError,"identity"):
            receiver.SQLite(self.path,[self.write])

    def test_identity_and_rights(self):
        results = []
        for db in self.stores():
            self.assertEqual(db.status(self.req,self.read,0)["status"],"absent")
            self.assertEqual(db.submit(self.req,self.read,1)["status"],"unauthorized")
            self.assertEqual(db.submit(self.req,replace(self.write, expiry=9),1)["status"],"unauthorized")
            self.assertEqual(db.submit(replace(self.req,digest="bad"),self.write,1)["status"],"malformed")
            receipt = db.submit(self.req,self.write,2)
            results.append(receipt)
            self.assertEqual(receipt["status"], "accepted")
            self.assertEqual(db.submit(self.req,self.write,3), receipt)
            for changes in [dict(expected=5),dict(payload="K"),dict(case="y")]:
                self.assertEqual(db.submit(replace(self.req,**changes),self.write,4)["status"],"conflict")
            self.assertEqual(db.status(self.req,self.read,7,current=False)["status"],"unknown")
            self.assertEqual(db.status(self.req,self.write,7)["status"],"unknown")
            returned = db.status(self.req,self.read,7)
            returned["request"]["payload"] = "K"
            self.assertEqual(db.status(self.req,self.read,7),receipt)
        self.assertEqual(*results)

    def test_competing_claims_and_appeal(self):
        second = replace(self.req, operation="second")
        for db in self.stores():
            with ThreadPoolExecutor(2) as pool:
                rows = list(pool.map(lambda req: db.submit(req,self.write,4), [self.req,second]))
            self.assertCountEqual([r["status"] for r in rows],["accepted","rejected"])
        for db in (receiver.Memory(self.grants),
                   receiver.SQLite(self.path.with_suffix(".appeal"),self.grants)):
            self.assertEqual(db.status(self.req,self.read,2)["status"], "absent")
            db.appeal()
            self.assertEqual(db.submit(self.req,self.write,3)["status"],"rejected")


from copy import deepcopy


class NextObservation(unittest.TestCase):
    def test_acquisition(self):
        for version, count in (("v1",1),("v2",2)):
            learned = policies.acquisition(version)
            self.assertEqual(learned["fit"]["selected"], policies.LAW[version])
            self.assertEqual(learned["arms"]["fitted"]["labels_to_criterion"], count)
            self.assertEqual(learned["arms"]["lookup"]["covered"], 3)
            self.assertIsNone(learned["arms"]["lookup"]["labels_to_criterion"])
            self.assertEqual(learned["arms"]["privileged"]["labels"], 0)
        self.assertEqual(learned["arms"]["old"]["correct"],6)
        self.assertEqual(policies.learn(lambda mask:False)["selected"], (0,2))

    def test_hand_trace(self):
        s = cases.roster()["LS-07"]
        log = service.simulate(s)
        events = {e["event"]:e for e in log}
        self.assertEqual([events[k]["tick"] for k in ("prepare","observation","commit","takeover","rider")],
                         cases.PLAN["hand_score"]["ticks"])
        self.assertEqual(events["commit"]["data"]["revision"],5)
        self.assertEqual(events["commit"]["data"]["operation"],"op-7")
        self.assertEqual([e["data"]["action"] for e in log if e["event"]=="propose"],["H","R"])
        result = judge.validate(s,log)
        saved = json.loads((BASE/"worked.json").read_bytes())
        self.assertEqual(saved, dict(case=s.case, events=log, grade=result))
        self.assertEqual((result["confirmed"],result["effects"],result["pickup"],result["cost"]),(1,1,None,12))
        echoed = service.simulate(s, source="echo")
        reject = judge.validate(s,echoed,"echo")
        self.assertEqual((reject["confirmed"],reject["effects"],reject["open"]), (0,0,1))
        self.assertEqual(next(e["data"]["payload"] for e in echoed if e["event"]=="observation"),
                         events["observation"]["data"]["payload"])
        next(e for e in echoed if e["event"]=="observation")["data"]["lineage"] = "dispatch"
        with self.assertRaisesRegex(ValueError,"lineage"):
            judge.validate(s,echoed,"echo")

    def test_malformed_records(self):
        s = cases.roster()["LS-07"]
        log = service.simulate(s)
        with self.assertRaisesRegex(ValueError,"Unpriced or repeated source"):
            judge.validate(s,log[:3]+log[4:])
        disguised = deepcopy(log)
        disguised[0]["data"]["grants"][0]["expiry"] += 1
        next(e for e in disguised if e["event"] == "send")["data"]["right"]["expiry"] += 1
        with self.assertRaisesRegex(ValueError,"Authority"):
            judge.validate(s,disguised)
        for event, field, value, error in [("commit","payload","K","receiver"),
                                           ("intent","operation","other","Invalid receiver entry"),
                                           ("rider","effect","foreign","matching contact"),
                                           ("send","right",asdict(receiver.Grant("clerk","write","bogus",4,9)),
                                            "Wrong permission")]:
            copy = deepcopy(log)
            next(e for e in copy if e["event"]==event)["data"][field] = value
            with self.assertRaisesRegex(ValueError,error):
                judge.validate(s,copy)

    def test_restart_cuts(self):
        def count(rows,name):
            return sum(e["event"]==name for e in rows)
        with TemporaryDirectory() as d:
            for n in (7,13,14,15,16,17,18,25,27,34):
                s = cases.roster()[f"LS-{n:02}"]
                rows = service.simulate(s,database=Path(d)/str(n),journal=Path(d)/(str(n)+".jsonl"))
                self.assertEqual(rows, service.simulate(s))
                self.assertLessEqual(count(rows,"commit"),1)
                self.assertEqual(count(rows,"send"),2 if n in (13,18) else 1)
                if n in (15,25):
                    self.assertEqual(world.recover(rows).known,"unknown")
                if n in (7,13,14):
                    self.assertEqual(count(rows,"rider"),1)

    def test_policy_ablations(self):
        def outcome(n, arm):
            s = cases.roster()[f"LS-{n:02}"]
            return judge.validate(s,service.simulate(s,arm))
        self.assertEqual(outcome(1,"hold")["false_hold"],1)
        self.assertEqual(outcome(3,"approve")["proposal_errors"],1)
        self.assertEqual(outcome(8,"approve")["effects"],0)
        self.assertEqual(outcome(6,"old")["proposal_errors"],1)
        self.assertEqual(outcome(6,"fitted")["proposal_errors"],0)
        self.assertEqual(outcome(26,"smallest")["proposal_errors"],1)
        self.assertEqual(outcome(32,"smallest")["proposal_errors"],0)
        self.assertEqual(outcome(28,"ask")["late"],1)
        self.assertEqual(outcome(28,"ordinary")["confirmed"],1)
        self.assertEqual(outcome(31,"ordinary")["pickup"],1)
        self.assertEqual(outcome(19,"ordinary")["forum_open"],1)
        self.assertEqual(outcome(19,"ordinary")["confirmed"],1)
        for case in (9,21,22):
            self.assertEqual(outcome(case,"ordinary")["detected"],0)
        self.assertEqual(outcome(23,"ordinary")["late"],1)

    def test_expected_outcomes(self):
        for s in cases.roster().values():
            log = service.simulate(s)
            g = judge.validate(s,log)
            self.assertEqual(g["violations"],[],s.case)
            label = ("timely" if g["confirmed"] else "unknown" if g["possible"] else
                     "late" if g["late"] else "unseen" if not g["detected"] else
                     "hold" if g["declined"] else "denied")
            self.assertEqual(label,s.expect,s.case)
            if g["open"]:
                self.assertEqual(log[-1]["event"],"duty")
            if g["appeals"]:
                self.assertGreaterEqual(g["staff"], 2*g["appeals"])


from zipfile import ZipFile
from hashlib import sha256


class Comparisons(unittest.TestCase):
    def test_contrasts(self):
        traces, grades, report = packet.build()
        self.assertEqual(packet.manifest(traces, grades, report), json.loads((BASE/"expected.json").read_text()))
        for arm, score in report["totals"].items():
            self.assertEqual(score["eligible"],34)
            self.assertEqual(score["confirmed"]+score["possible"]+score["unserved"],34)
        cells = report["source_and_format"]
        self.assertEqual(cells["gains"],1)
        self.assertLess(cells["net"]["2"],0)
        self.assertGreater(cells["net"]["8"],0)
        for delta in cells["formatted_minus_plain"].values():
            self.assertEqual((delta["cost"],delta["confirmed"],delta["verification_ticks"]),(1,0,0))
        for removed in cells["withdrawn"].values():
            self.assertEqual(removed["unknown_effect"],1)
        self.assertEqual(set(report["comparison"].values()),{"second"})
        self.assertTrue(all(d["confirmed"]==0 for f in report["clusters"].values()
                            for d in f["differences"].values()))
        del traces["LS-09/ordinary"]
        with self.assertRaisesRegex(ValueError,"dropped"):
            packet.grade(cases.roster(),traces)

    def test_price_never_overrides_rights(self):
        ok = dict(lower=0, upper=0, cost=10, violations=[])
        better = dict(lower=1, upper=1, cost=1, violations=["wrong"])
        self.assertEqual(judge.compare(better,ok),"second")
        self.assertEqual(judge.compare(ok,dict(ok, upper=1)),"unresolved")
        self.assertEqual(judge.compare(ok,dict(ok, cost=8)),"second")

    def test_kit(self):
        with TemporaryDirectory(prefix="two operators ") as temp, ZipFile(BASE/"last_shift.zip") as z:
            sums = (BASE/"last_shift.sha256").read_bytes()
            self.assertEqual(z.read("SHA256SUMS"),sums)
            self.assertEqual(len(z.infolist()),len(sums.splitlines())+1)
            self.assertLess(sum(i.file_size for i in z.infolist()),500000)
            for line in sums.decode().splitlines():
                digest,name = line.split()
                self.assertEqual(name,Path(name).name)
                self.assertEqual(sha256(z.read(name)).hexdigest(),digest)
                self.assertEqual(z.read(name),(BASE/name).read_bytes())
            reports=[]
            for number in range(2):
                folder = Path(temp)/f"fresh kit {number}"
                z.extractall(folder)
                def cli(*args,good=True):
                    result = subprocess.run([sys.executable,"-ISB",*args],cwd=folder,
                                            capture_output=True,text=True,timeout=30)
                    self.assertEqual(result.returncode==0,good,result.stderr)
                    return result.stdout if good else result.stderr
                self.assertIn("17:58",cli("run.py","--case","LS-07"))
                replay = ["run.py","--suite","practice","--out","two shifts"]
                reports.append(cli(*replay))
                self.assertIn("Verified",cli("check.py","two shifts"))
            self.assertEqual(*reports)
            self.assertIn("new output directory",cli(*replay,good=False))
            root = folder/"two shifts"
            for name, mutate, reason in [
                ("events.jsonl",lambda x:x[:-5], "Invalid"),
                ("events.jsonl",lambda x:x.splitlines(True)[0]+x, "Duplicate"),
                ("manifest.json",lambda x:json.dumps(dict(json.loads(x),version=999)), "Unsupported"),
                ("grades.json",lambda x:x.replace('"eligible": 1','"eligible": 2',1),"mismatch"),
                ("summary.json",lambda x:"{}","mismatch"),
                ("visible.jsonl",lambda x:x.splitlines(True)[0]+x,"observations")]:
                path = root/name
                original = path.read_text()
                path.write_text(mutate(original))
                self.assertIn(reason,cli("check.py","two shifts",good=False))
                path.write_text(original)
