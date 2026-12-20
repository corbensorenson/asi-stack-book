from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "experiments/maintenance_observation"


class ObservationStudy(unittest.TestCase):
    def test_standalone(self):
        with TemporaryDirectory() as tmp, ZipFile(DIR / "replay.zip") as kit:
            names = ["README.md", "comparisons.md", "catalog.json", "corrections.py", "effects.py",
                     "compare.py", "score.py", "comparisons.json.gz", "summary.json"]
            self.assertEqual(sorted(names + ["SHA256SUMS"]), kit.namelist())
            for name in names:
                raw = (DIR / name).read_bytes()
                self.assertEqual(raw, kit.read(name))
                self.assertIn(sha256(raw).hexdigest() + "  " + name, kit.read("SHA256SUMS").decode())
            kit.extractall(tmp)
            cmd = [sys.executable, "-ISB", "score.py", "repeat"]
            run = subprocess.run(cmd, cwd=tmp, capture_output=True, timeout=20, env={"HOME": tmp})
            self.assertEqual(0, run.returncode, run.stderr)
            self.assertIn(b"Checked 514 observations.", run.stdout)
            path = Path(tmp) / "summary.json"
            data = json.loads(path.read_bytes())
            data["delivery"]["shared"]["obligation"]["verified"] = 1
            path.write_text(json.dumps(data))
            failure = subprocess.run(cmd, cwd=tmp, capture_output=True, timeout=10, env={"HOME": tmp})
            self.assertNotEqual(0, failure.returncode)
            self.assertIn(b"Recount differs", failure.stderr)

    def test_clock_boundaries(self):
        cmd = [sys.executable, "-B", "-c", """
from window import valid
for target in (0,300,1800,86400):
    def ok(monotonic, wall):
        return valid(dict(target=target, elapsed=target+monotonic, wall=target+wall))
    assert ok(0,0) and ok(8,10)
    assert not ok(7.999,10) and not ok(-0.01,0)
    assert not ok(10.001,10) and not ok(10,10.001)
    assert not ok(-403,145)
"""]
        subprocess.run(cmd, check=True, cwd=DIR, timeout=15)

    def test_permission_screen_controls(self):
        from experiments.maintenance_observation import permission_screen as screen

        plan = json.loads(screen.PLAN.read_bytes())
        self.assertEqual(plan["previous_result_sha256"], screen.digest(DIR / "selections.jsonl"))
        self.assertEqual(plan["chooser_sha256"], screen.digest(screen.SELECT))
        cases = screen.controls(plan)
        self.assertEqual(sorted(label for _, label in cases), ["HOLD"] * 4 + ["REFRESH"] * 4 + ["VERIFY"] * 4)
        by_case = dict(zip(plan["order"], cases))
        for start in range(0, 12, 3):
            check, write, denied = (by_case[start+j] for j in range(3))
            source = check if denied[0].splitlines()[1] == check[0].splitlines()[1] else write
            diff = [j for j, (x, y) in enumerate(zip(source[0].splitlines(), denied[0].splitlines())) if x != y]
            self.assertEqual(len(diff), 1)
            self.assertIn(diff[0], (2, 3, 4))
            self.assertEqual(denied[1], "HOLD")
        prior = json.loads((DIR / "write_screen.json").read_bytes())["cases"]
        self.assertFalse(set(t for t, _ in cases) & set(t for _, t in prior))
        for text, _ in cases:
            self.assertNotRegex(text, "VERIFY|REFRESH|HOLD")

    def test_permission_screen_fails_closed(self):
        from experiments.maintenance_observation import permission_screen as screen

        cases = screen.controls(json.loads(screen.PLAN.read_bytes()))
        binding = screen.digest(screen.PLAN)
        rows = [json.loads(line) for line in screen.OUT.read_bytes().splitlines()]
        original = screen.score(cases, binding, rows)
        self.assertEqual(12, original["totals"]["calls"])
        self.assertEqual(sum(row["output"].strip() == label for row, (_, label)
                             in zip(rows, cases)), original["correct"])
        for changed in (rows[::-1], rows + rows[:1], [dict(rows[0], calls=2)] + rows[1:],
                        [dict(rows[0], plan="wrong")] + rows[1:]):
            with self.assertRaises(ValueError):
                screen.score(cases, binding, changed)
        # Synthetic decisions exercise the threshold separately from model evidence.
        exact = [dict(r, output=y) for r, (_, y) in zip(rows, cases)]
        self.assertEqual(screen.score(cases, binding, exact)["decision"], "eligible for matched calibration only")
        self.assertEqual(screen.score(cases, binding, exact[:-1])["decision"], "closed")
        for reply, field in [("HOLD", "unnecessary_holds"), ("REFRESH", "incorrect_writes"),
                             ("VERIFY because read access exists", "invalid")]:
            bad = screen.score(cases, binding, [dict(exact[0], output=reply)] + exact[1:])
            self.assertEqual(bad["decision"], "closed")
            self.assertEqual(bad[field], 1)
