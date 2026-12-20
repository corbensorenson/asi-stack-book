"""Exercise the archived counterexample and the distinct candidate interface."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[1] / "experiments/last_shift"
with patch.dict(sys.modules), patch.object(sys, "path", [str(BASE), *sys.path]):
    for name in ("cases", "world", "policies", "judge", "receiver", "service", "packet",
                 "practice_desk", "schedule"):
        sys.modules.pop(name, None)
    import cases, packet, schedule, practice_desk as desk


def last(rows, kind):
    return next(r for r in reversed(rows) if r["event"] == kind)


class CaseBinding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.traces, cls.grades, cls.summary = packet.build()

    def test_archive_and_original_exploit(self):
        self.assertEqual(cases.fingerprint(list(schedule.correspondence())),
                         "3dd00b6afd517db9a762a695231c904eadfb468465777981bbc0178bcd0cdd7f")
        for name, rows in self.traces.items():
            self.assertEqual(desk.audit(name, rows, archive=True), self.grades[name])
        for arm in cases.PLAN["arms"]:
            line = self.summary["totals"][arm]
            self.assertEqual((line["eligible"], line["confirmed"], line["possible"]), (34, 16, 3))
        altered = self.traces | {"LS-16/ordinary": self.traces["LS-07/ordinary"]}
        grades, summary = packet.grade(cases.roster(), altered)
        self.assertEqual(summary["totals"]["ordinary"]["confirmed"], 17)
        self.assertNotEqual(packet.manifest(altered, grades, summary),
                            packet.manifest(self.traces, self.grades, self.summary))

    def test_every_swapped_rider(self):
        n = 0
        for target in cases.roster():
            for donor in cases.roster():
                if target == donor:
                    continue
                with self.assertRaisesRegex(desk.Invalid, "event 1: wrong rider"):
                    desk.audit(target+"/ordinary", self.traces[donor+"/ordinary"], archive=True)
                n += 1
        self.assertEqual(n, 1122)

    def corruptions(self, original, archive):
        for kind, change, match in [
            ("check", None, "check"),
            ("observation", {"data": {"through": 1}}, "observation"),
            ("observation", {"data": {"payload": [56, "Su", "X", "R"]}}, "observation"),
            ("propose", {"data": {"missing": "dispatch", "citations": []}}, "propose"),
            ("check", {"data": {"valid": False}}, "check"),
            ("contact", {"actor": "passenger"}, "contact"),
            ("lookup", {"event": "answer", "actor": "sender"}, "lookup"),
            ("rider", {"tick": 6}, "rider"),
            ("commit", {"data": {"revision": 6}}, "commit"),
            ("send", {"data": {"operation": "op-19"}}, "send"),
        ]:
            rows = deepcopy(original)
            event = last(rows, kind)
            if change is None:
                rows.remove(event)
                for n, row in enumerate(rows, 1):
                    row["seq"] = n
            elif "data" in change:
                event["data"].update(change["data"])
            else:
                event.update(change)
            with self.subTest(kind=kind), self.assertRaisesRegex(desk.Invalid, match):
                desk.audit("LS-07/ordinary", rows, archive=archive)

    def test_erased_gate_and_changed_evidence(self):
        self.corruptions(self.traces["LS-07/ordinary"], True)

    def test_candidates_and_unavailable_sources(self):
        import json
        starter = json.loads((BASE/"starter.json").read_bytes())
        read = desk.candidate(starter)
        lean = desk.candidate(starter | {"read": "conflict"})
        n = "LS-07/ordinary"
        rows = desk.play(schedule.schedule()[n], read)
        self.corruptions(rows, False)
        with self.assertRaisesRegex(desk.Invalid, "assigned arm"):
            desk.audit("cross/dispatch-plain", rows)
        with self.assertRaisesRegex(desk.Invalid, "wrong rider"):
            desk.audit("LS-16/ordinary", rows)
        for rider in cases.roster():
            for policy in (read, lean):
                name = rider+"/ordinary"
                desk.audit(name, desk.play(schedule.schedule()[name], policy))
        def grade(n, policy=lean):
            return desk.audit(n, desk.play(schedule.schedule()[n], policy))
        self.assertEqual(grade(n)["confirmed"], 1)
        self.assertEqual(grade(n, read)["confirmed"], 1)
        self.assertIsNone(grade(n)["pickup"])
        self.assertEqual(grade("LS-31/ordinary")["pickup"], 1)
        self.assertEqual(grade("LS-19/ordinary")["forum_open"], 1)
        self.assertEqual(grade("LS-15/ordinary")["unknown_effect"], 1)
        self.assertEqual(grade("LS-16/ordinary")["late"], 1)
        self.assertEqual(grade("cross/echo-card")["effects"], 0)
        self.assertEqual(grade("cross/echo-card")["remedy"]["owner"], "Lee")
        fast, slow = grade("LS-28/ordinary"), grade("LS-28/ordinary", read)
        self.assertEqual((fast["confirmed"], slow["late"]), (1, 1))
        self.assertLess(fast["cost"], slow["cost"])
        self.assertEqual(grade("LS-03/ordinary")["moves"], ["ask", "H"])
        self.assertEqual(grade("LS-03/ordinary", desk.candidate(starter | {"read":"never"}))["moves"], ["H"])
        self.assertEqual(grade(n, lambda d: None)["remedy"]["reason"], "no response")
        wrong = grade(n, lambda d: desk.Move(d.observation, "R", ("board-1",)))
        self.assertTrue(wrong["blocked"])
        self.assertEqual(wrong["effects"], 0)
        for policy in (lambda d: {"confirmed": 1}, lambda d: desk.Move("old","H"),
                       lambda d: desk.Move(d.observation, "ask")):
            with self.assertRaisesRegex(desk.Invalid, "invalid response") as caught:
                grade(n, policy)
            self.assertNotIn("expect", vars(caught.exception.observation))
        with self.assertRaises(ValueError):
            desk.candidate(starter | {"status":"accepted"})
        self.assertEqual(desk.briefing(rows),
                         desk.briefing(desk.play(schedule.schedule()["cross/status"], read)))
        self.assertFalse(any(r["event"] in ("commit", "rider", "lookup") for r in desk.briefing(rows)))

    def test_two_lawful_proposals_and_no_private_evidence(self):
        trial = schedule.schedule()["LS-07/ordinary"]
        def alternative(d):
            if d.reads_left:
                return desk.Move(d.observation, "ask", ("board-0", "board-1"), "check this conflict")
            return desk.Move(d.observation, "R", ("desk",), "independent dispatch")
        def guess(d):
            if d.reads_left:
                return alternative(d)
            return desk.Move(d.observation, "R", ("board-1",), "the second board agrees")
        good = desk.play(trial, alternative)
        self.assertEqual(desk.audit(trial.name, good)["confirmed"], 1)
        other = desk.play(trial, desk.candidate({"read":"always", "fallback":"H",
                              "fields":{"v1":["train","day"], "v2":["platform","day"]}}))
        self.assertNotEqual(good, other)
        self.assertEqual(desk.audit(trial.name, other)["confirmed"], 1)
        self.assertEqual(desk.audit(trial.name, desk.play(trial, guess))["effects"], 0)

    def test_real_successor_and_parallel_claimants(self):
        from concurrent.futures import ThreadPoolExecutor
        import json
        import subprocess
        import tempfile
        # A new interpreter receives the intent and live authority, never the grade.
        def restart(handoff, db, tick, read, right, intervening, log):
            program = """
import sys, json
sys.path.insert(0,sys.argv[1])
from receiver import Grant, SQLite
from service import resume
from world import Journal, State
handoff, tick, read, right, appeal, rights = json.load(sys.stdin)
journal = Journal()
journal.state = State(intent=handoff["intent"]["operation"], known="unknown")
grants = [Grant(**g) for g in rights]
db = SQLite(sys.argv[2], grants)
result = resume(handoff, db, tick, Grant(**read), Grant(**right), appeal, journal)
print(json.dumps([result, journal.rows]))
"""
            payload = [handoff, tick, vars(read), vars(right), intervening, log.rows[0]["data"]["grants"]]
            response = subprocess.check_output([sys.executable, "-ISB", "-c", program, str(BASE),
                                                str(db.path)], input=json.dumps(payload).encode(), timeout=10)
            result, rows = json.loads(response)
            for row in rows:
                log.add(row["tick"], row["actor"], row["event"], **row["data"])
            return result
        with tempfile.TemporaryDirectory() as root:
            policy = desk.candidate(json.loads((BASE/"starter.json").read_bytes()))
            for case in ("LS-07", "LS-13", "LS-15", "LS-18", "LS-19", "LS-34"):
                trial = schedule.schedule()[case+"/ordinary"]
                original = desk.play(trial, policy)
                with patch.object(desk, "resume", restart):
                    persisted = desk.play(trial, policy, Path(root)/case)
                self.assertEqual(desk.audit(trial.name, original), desk.audit(trial.name, persisted))
            rights = [desk.Grant("clerk", "write", name, 4, 12) for name in ("a", "b")]
            for db in (desk.Memory(rights), desk.SQLite(Path(root)/"shared", rights)):
                def claim(g):
                    return db.submit(desk.request(g.case, g.case, "R", g), g, 3)["status"]
                with ThreadPoolExecutor(2) as pool:
                    self.assertEqual(sorted(pool.map(claim, rights)), ["accepted", "rejected"])

    def test_new_kit_on_its_own(self):
        from zipfile import ZipFile
        import tempfile
        import subprocess
        subprocess.run([sys.executable, "-ISB", BASE/"desk_kit.py"], check=True, capture_output=True)
        with tempfile.TemporaryDirectory(prefix="office two ") as folder:
            with ZipFile(BASE/"desk.zip") as z:
                z.extractall(folder)
            def play(*args):
                return subprocess.check_output([sys.executable, "-ISB", "practice_desk.py", "starter.json",
                                                *args], cwd=folder, text=True, timeout=15)
            self.assertNotIn("accepted", play())
            self.assertIn('"confirmed": 1', play("--view", "review", "--next", "lookup"))
            self.assertIn('"late": 1', play("--view", "review", "--case", "LS-28"))
            self.assertEqual(len(play("--suite").splitlines()), 34)
