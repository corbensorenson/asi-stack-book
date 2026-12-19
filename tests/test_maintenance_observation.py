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
