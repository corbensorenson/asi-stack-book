"""Recount the queue study from the delivered ZIP without Git or site packages."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

DIR = Path(__file__).resolve().parents[1] / "experiments/review_capacity"


class ReviewCapacity(unittest.TestCase):
    def test_replay(self):
        files = "README.md protocol.md log.md study.py model.py figures.py constant.json.gz bursts.json.gz summary.json explorer.template explore.html tradeoffs.svg".split()
        with TemporaryDirectory() as tmp, ZipFile(DIR / "replay.zip") as kit:
            self.assertEqual(kit.namelist(), sorted(files + ["SHA256SUMS"]))
            for name in files:
                data = (DIR / name).read_bytes()
                self.assertEqual(kit.read(name), data)
                self.assertIn(sha256(data).hexdigest() + "  " + name, kit.read("SHA256SUMS").decode())
            kit.extractall(tmp)
            for script in ("study.py", "figures.py"):
                run = subprocess.run([sys.executable, "-ISB", script], cwd=tmp, env={"HOME":tmp},
                                     timeout=60, capture_output=True)
                self.assertEqual(run.returncode, 0, run.stderr)

    def test_accounting(self):
        for pattern in ("constant", "bursts"):
            archive = json.loads(gzip.decompress((DIR / f"{pattern}.json.gz").read_bytes()))
            self.assertEqual(128, len(archive["cells"]))
            for key, result in archive["cells"].items():
                _, _, rate, budget, _, recovery, price = key.split("-")
                for name, arm in result["arms"].items():
                    n = arm["counts"]
                    self.assertEqual(int(rate)*64*32, n["offered"])
                    self.assertEqual(n["offered"], sum(n[k] for k in ("useful","harmful","pending","dropped","rejected")))
                    self.assertEqual(n["slots"], n["initiated"] + n["extra"] + n["repair_slots"])
                    self.assertLessEqual(n["slots"], int(budget)*64*32)
                    self.assertEqual(n["restored"] + n["outstanding"], n["harmful"] if recovery == "repair" else 0)
                    cost = (n["slots"] + (n["offered"] + n["transactions"] + n["records"])/10
                            + int(price) * (n["harmful"] - .75*n["restored"]))
                    self.assertAlmostEqual(arm["cost_per_useful"], cost/n["useful"], delta=1e-6)
                    self.assertAlmostEqual(arm["loss_per_shift"],
                        (cost + 5 * (n["correct"] - n["useful"])) / (64*32), delta=1e-6)
                    if name == "limit":
                        self.assertEqual(0, n["pending"])
                for method, other in (("handoff","routed"), ("record","transaction")):
                    def counts(policy):
                        return result["arms"][policy]["counts"]
                    self.assertEqual({**counts(method), "records":0}, counts(other))
            self.assertEqual(61, len(archive["prices"]["90-80-4-4-shared-final"]["routed"]["points"]))
            self.assertEqual([0,0,0], archive["free_record"])
