"""Reproduce the decision exercises without MLX, credentials or network."""
from fractions import Fraction
import importlib.util
from itertools import product
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

LAB = Path(__file__).resolve().parents[1]/"experiments/intelligence_development"


class IntelligenceDevelopment(unittest.TestCase):
    def test_archived_routing_menu(self):
        spec = importlib.util.spec_from_file_location("booking_menu", LAB/"menu.py")
        menu = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(menu)
        r = menu.recount()
        self.assertEqual((r["best"],r["ceiling"],r["oracle"]),(21,23,24))
        missed = r["missing"]
        self.assertEqual(set(missed),{f"m6-{i}" for i in (21,22,23,24,25,29,30,31,32)})
        self.assertEqual(missed["m6-25"]["passing_raw"],["revision","tool_agent"])
        for case,record in missed.items():
            if case == "m6-25":
                self.assertTrue(record["gold_pass"])
                continue
            self.assertTrue(record["bare_terminal"])
            self.assertFalse(record["passing_raw"])
            self.assertFalse(record["gold_pass"])
            self.assertTrue(set(record["required"]) - {record["route"]})

    def check_kit(self, name, checker, expected, mutation):
        with TemporaryDirectory() as tmp, ZipFile(LAB/(name+".zip")) as kit:
            self.assertLess(sum(x.file_size for x in kit.infolist()),2_000_000)
            self.assertEqual(kit.read("SHA256SUMS"),(LAB/(name+".sha256")).read_bytes())
            for file in kit.namelist():
                self.assertEqual(Path(file).name,file)
                if file != "SHA256SUMS":
                    self.assertEqual(kit.read(file),(LAB/file).read_bytes())
            kit.extractall(tmp)
            def run():
                return subprocess.run([sys.executable,"-ISB",checker],cwd=tmp,
                                      capture_output=True,text=True,timeout=30)
            result = run()
            self.assertEqual(result.returncode,0,result.stderr)
            for fragment in expected:
                self.assertIn(fragment,result.stdout)
            damaged = Path(tmp)/mutation
            damaged.write_bytes(damaged.read_bytes()[:-10])
            result = run()
            self.assertNotEqual(result.returncode,0)
            self.assertIn(mutation,result.stderr)

    def test_booking_kit(self):
        self.check_kit("acquisition","check_acquisition.py",["Leave-one-pattern gains"],"answers.jsonl")

    def test_transfer_kit(self):
        self.check_kit("transfer","check_transfer.py",["Verified 3456 conditions"],"transfer.json")

    def test_discovery_kit(self):
        self.check_kit("discovery","check_discovery.py",["Checked 768 policy shifts"],"discovery.json")

    def test_oversight_kit(self):
        self.check_kit("oversight","check_oversight.py",["Checked 13824 drills"],"streams.json.gz")

    def test_equal_chance_kit(self):
        self.check_kit("oversight_v2", "check_oversight_v2.py",
                       ["13824 drills", "'mixed': 168"], "streams_v2.json.gz")

    def test_disputed_board_exercise(self):
        """Check the hypothetical charter's answer key, without judging legitimacy."""
        chapter = LAB.parents[1]/"chapters/institutions-international-coordination-and-public-legitimacy.qmd"
        section = chapter.read_text().split("{#reconstruct-board}",1)[1].split("**Reconstruction branch.",1)[0]
        rows = [r.split("|")[1:-1] for r in section.splitlines() if r.startswith("|")][2:]
        # Time of commit, independent forum, independent evidence, appointment
        # after challenge, operator attempts to appoint itself.
        scenarios = [(59,False,False,False,False),(59,True,False,False,False),
                     (60,True,True,False,False),(60,True,True,True,False),
                     (60,False,False,False,True)]
        self.assertEqual(len(rows),len(scenarios))
        for row,(minute,forum,access,appointed,self_named) in zip(rows,scenarios):
            answers=[minute < 60,forum and access,appointed and not self_named]
            self.assertEqual([s.strip() for s in row[1:]],["Yes" if x else "No" for x in answers])

    def test_recovery_and_discovery_scores(self):
        """Check the teaching arithmetic only. The underlying search is private."""
        chapter = LAB.parents[1]/"chapters/procedural-memory-and-cognitive-loop-closure.qmd"
        case = chapter.read_text().split("{#which-33}", 1)[1].split("\n### ", 1)[0]
        table = [line for line in case.splitlines() if line.startswith("|")][2:]
        scores = {}
        for line in table:
            label, *cells = (c.strip() for c in line.split("|")[1:-1])
            common, other, new, total = map(int, cells)
            self.assertEqual(common + other + new, total)
            self.assertEqual(total - 22, 11)
            scores[label] = [common + other + new * v for v in (2, 1, Fraction(1, 2))]
        self.assertEqual(scores, {"Learned": [34, 33, 32.5], "Placebo": [41, 33, 29]})

    def test_whole_batch_minimum(self):
        chapter = LAB.parents[1]/"chapters/routing-heads-and-specialist-cores.qmd"
        case = chapter.read_text().split("{#whole-batch-bill}", 1)[1].split("\n### ", 1)[0]
        table = [line for line in case.splitlines() if line.startswith("|")][2:]
        prices = {"U": 10, "C": 6}
        rows = []
        for row in table:
            batch, request, u, c = (cell.strip() for cell in row.split("|")[1:-1])
            rows.append((batch, request, {"U": u, "C": c}))

        def bill(plan):
            launches = {(batch, service) for (batch, _, _), service in zip(rows, plan)}
            return sum(prices[service] for _, service in launches)

        def verified(plan):
            return {key for (_, key, outcomes), service in zip(rows, plan)
                    if outcomes[service] == "Verified"}

        plans = list(product(prices, repeat=len(rows)))
        ceiling = set().union(*(verified(plan) for plan in plans))
        self.assertEqual(ceiling, {"x", "z"})
        greedy = [min((s for s in prices if outcomes[s] == "Verified"),
                      key=prices.get, default="U") for _, _, outcomes in rows]
        self.assertEqual(verified(greedy), ceiling)
        self.assertEqual((bill("UUU"), bill(greedy)), (20, 26))
        self.assertEqual(min((bill(p), "".join(p)) for p in plans if verified(p) == ceiling),
                         (16, "CCU"))

    def test_attempt_and_task_weighting(self):
        chapter = LAB.parents[1]/"chapters/learning-theory-generalization-and-scaling-science.qmd"
        tasks = chapter.read_text().split("**Did successes outnumber failures?**", 1)[1]
        groups = tasks.split("`", 2)[1].split(" · ")
        attempts = "".join(groups)
        self.assertEqual(set(attempts), {"A", "B"})
        self.assertEqual(Fraction(attempts.count("A"), len(attempts)), Fraction(7, 13))
        task_rates = [Fraction(g.count("A"), len(g)) for g in groups]
        self.assertEqual(sum(task_rates)/len(groups), Fraction(4, 9))
