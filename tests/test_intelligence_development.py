"""Reproduce the decision exercises without MLX, credentials or network."""
import importlib.util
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
