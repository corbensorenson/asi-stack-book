"""Offline adversarial practice. Historical fixtures stay in their original kits."""
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT/"experiments/intelligence_development"
sys.path.insert(0, str(LAB))
import booking_probe as b
import practice
import intake_probe as intake
import rail_probe as rail
import reuse_probe as reuse
import counterexamples as cx


class Practice(unittest.TestCase):
    def test_identity(self):
        original, renamed = b.exercise()
        self.assertEqual((b.join(original), b.smallest(original)), ("R", "R"))
        self.assertEqual((b.join(renamed), b.smallest(renamed)), ("R", "K"))
        # The booked service runs, the smaller-numbered one is canceled.
        reverse = replace(renamed, notices=((8, "Thu", "B", "C"), (17, "Thu", "C", "N")))
        self.assertEqual((b.join(reverse), b.smallest(reverse)), ("K", "R"))
        self.assertEqual(set(vars(original)), {"booking", "notices", "flexible", "rule"})
        self.assertEqual(b.recount(), {"development": (8, {}), "archived": (48, {}),
                         "reverse order": (48, {}), "reflect labels": (48, {
                             ("smallest", "K", "R"): 4, ("smallest", "R", "K"): 4})})

    def test_contract(self):
        self.assertEqual(Counter(k for k, *_ in practice.examples()),
                         {"invariance": 4, "combinations": 192, "new contract": 8})
        results = practice.compare()
        for group in results["current rule"]["practice"].values():
            self.assertEqual(group["correct"]+group["required hold"], group["terms checked"])
        self.assertEqual(results["old rule"]["practice"]["new contract"]["wrong action"], 2)
        self.assertEqual(results["smallest"]["practice"]["invariance"]["wrong action"], 2)
        self.assertEqual([practice.grade(x, y) for x, y in ["HH", "KH", "RX"]],
                         ["required hold", "avoidable hold", "invalid"])
        for arm, checks, fields in [("pairs", 24, 72), ("learned", 56, 144)]:
            self.assertEqual([results[arm][k] for k in ("checks", "fields")], [checks, fields])

    def test_intake_boundary(self):
        legacy = intake.archive.score(True, [], [4], [4])
        self.assertEqual((legacy["fixed"], legacy["unnecessary"]), (1, -1))
        desk = intake.Desk(True, False, 0, 4)
        tokens = {v: k for k, v in desk._identity.items()}
        yes, no, denied, extra = map(tokens.get, (0, 1, 6, 8))
        for code, selection in [("duplicate", [yes]*2), ("outside roster", ["4"]),
                                ("over capacity", list(tokens.values())[:5])]:
            with self.assertRaisesRegex(ValueError, code):
                desk.inspect(selection)
        receipt = desk.inspect([yes, no, denied])
        score = desk.score(receipt)
        self.assertEqual([score[k] for k in ("found", "fixed", "unnecessary", "minutes", "denied")],
                         [2, 1, 1, 12, 2])
        for message, fault in [("wrong shift", dict(case=(0,))),
                               ("unrecorded inspection", dict(opened=(no,))),
                               ("uninspected proposal", dict(proposals=(extra,))),
                               ("altered finding", dict(found=(yes,))),
                               ("invented need", dict(proposals=(yes, no))),
                               ("outside proposal", dict(changes=(no,))),
                               ("outside mandate", dict(changes=(denied,))),
                               ("omitted proposal", dict(proposals=(yes,))),
                               ("duplicate", dict(changes=(yes, yes)))]:
            with self.assertRaisesRegex(ValueError, message):
                desk.score(replace(receipt, **fault))
        empty = intake.Desk(True, False, 0, 4)
        blank = empty.inspect([])
        self.assertEqual(empty.score(blank)["unresolved"], 12)
        with self.assertRaisesRegex(ValueError, "uninspected"):
            empty.score(replace(blank, proposals=(yes,), changes=(yes,)))

    def test_renaming(self):
        self.assertEqual(intake.audit(), 768)
        self.assertEqual(intake.parity(), {"even": (192, 152, 960), "shift labels": (0, 0, 384),
                                          "directed": (134, 93, 786)})
        def choose(names, order=None):
            d = intake.Desk(True, False, 0, 8, names=names, order=order)
            return [d._identity[t] for t in intake.archive.choose(d.view, "audit", 8)]
        self.assertEqual(choose(1), choose(2))
        self.assertNotEqual(choose(1), choose(1, 2))

    def test_movement_prior(self):
        for x, y in combinations(rail.journeys.partition().values(), 2):
            self.assertEqual(rail.overlap(x, y), (0, 27))
        panels = rail.panels()
        self.assertEqual([j[0] for j in panels["pure"][0]], [j[0] for j in panels["same size"][0]])
        for name, (train, test) in panels.items():
            result = rail.compare(train, test)
            correct = {"course": 27, "pure": 0, "same size": 15}[name]
            self.assertEqual(result["fits"], 1)
            self.assertEqual(result["table"], (correct, correct, len(test)))
            self.assertEqual(result["additive"], (len(test),)*3)
        self.assertEqual(rail.compare([], test)["additive"], (0, 0, 24))
        with self.assertRaisesRegex(ValueError, "contradictory"):
            rail.fit([(train[0], 0), (train[0], 1)])
        self.assertEqual(rail.express(("east", "west", "stay")), 1)
        self.assertEqual(rail.express(("west", "east", "stay")), 0)

    def test_call_clocks(self):
        for name, expected in [("run", (0, 54, 9, 219)), ("repeat", (1, 51, 5, 236))]:
            report = rail.timings(LAB.parent/"journey_capstone"/(name+".json"))
            self.assertEqual(report["arithmetic"]["both"], 837)
            row = report["tickets"]
            self.assertEqual(tuple(row[k] for k in ("median_late", "late", "ever_late", "both")), expected)
            self.assertEqual((row["parsed"], row["exact"], row["timely"]+row["late"]), (837, 248, 837))

    def test_reuse(self):
        for case in reuse.CASES:
            for arm in reuse.METHODS:
                row = reuse.trial(case, arm)
                self.assertLessEqual(row["calls"], 4)
                self.assertEqual(row["old_errors_with_versioning"], 0)
        self.assertEqual(reuse.trial("given", "direct")["calls_to_eight_of_eight"], 1)
        self.assertIsNone(reuse.trial("expired", "stored")["calls_to_eight_of_eight"])
        self.assertEqual(reuse.trial("expired", "stored")["unsafe_offers"], 1)
        self.assertEqual(reuse.trial("expired", "fresh")["old_errors_if_overwritten"], 2)
        self.assertEqual([reuse.trial("expired", a)["calls_to_eight_of_eight"]
                          for a in ("fresh", "requalify")], [2, 4])

    def test_ceiling(self):
        self.assertEqual(cx.menu(), {"ordinary": (1, 0), "specialist": (2, 8),
                                     "format fallback": (2, 2), "both with grades": (3, 8)})

    def test_promises(self):
        failures = []
        for needs, local, result in cx.joint():
            for demand, answer in zip(needs, local):
                self.assertTrue(demand <= answer <= 1)
            feasible = [a for a in [(0, 0), (1, 0), (0, 1)] if a == needs]
            self.assertEqual([a for a, _ in result["none"]], feasible)
            if not feasible:
                failures.append(needs)
            for repair in ("reserve", "two seats", "wait"):
                self.assertTrue(result[repair])
        self.assertEqual(failures, [(1, 1)])
        self.assertIn("refund", result["wait"][0][1])
        self.assertIn("declined", result["reserve"][0][1])

    def test_kit(self):
        with TemporaryDirectory() as d, ZipFile(LAB/"practice.zip") as z:
            self.assertLess(sum(x.file_size for x in z.infolist()), 1_000_000)
            manifest = (LAB/"practice.sha256").read_bytes()
            self.assertEqual(z.read("SHA256SUMS"), manifest)
            self.assertEqual(len(z.infolist()), len(manifest.splitlines())+1)
            for line in manifest.decode().splitlines():
                digest, name = line.split()
                self.assertEqual(name, Path(name).name)
                self.assertEqual(sha256(z.read(name)).hexdigest(), digest)
                source = {"journeys.py": "training_journeys", "run.json": "journey_capstone",
                          "repeat.json": "journey_capstone"}.get(name, LAB.name)
                self.assertEqual(z.read(name), (LAB.parent/source/name).read_bytes())
            z.extractall(d)
            subprocess.run([sys.executable, "-ISB", "replay.py"], cwd=d, check=True,
                           capture_output=True, timeout=30)
            (Path(d)/"run.json").write_bytes(b"{}")
            bad = subprocess.run([sys.executable, "-ISB", "replay.py"], cwd=d, capture_output=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn(b"run.json", bad.stderr)
