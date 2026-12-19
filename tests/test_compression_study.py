"""Test the public compression archive independently from the working tree."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT/"experiments/compression"


class CompressionStudy(unittest.TestCase):
    def test_replay(self):
        with tempfile.TemporaryDirectory() as folder, ZipFile(STUDY/"compression.zip") as z:
            members = {str(p.relative_to(STUDY)) for p in STUDY.rglob("*")
                       if p.is_file() and p.suffix in {".md",".py",".json",".csv",".jsonl",".txt"}}
            self.assertCountEqual(z.namelist(),members|{"SHA256SUMS"})
            sums = dict(line.split("  ")[::-1] for line in z.read("SHA256SUMS").decode().splitlines())
            self.assertEqual(set(sums),members)
            for name in members:
                data = z.read(name)
                self.assertEqual((STUDY/name).read_bytes(),data)
                self.assertEqual(hashlib.sha256(data).hexdigest(),sums[name])
                target = Path(folder)/name
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(data)
            for script in ("score.py","recount.py","test_study.py","report.py"):
                result = subprocess.run([sys.executable,"-B","-S",script],cwd=folder,
                                        capture_output=True,text=True,timeout=60)
                self.assertEqual(result.returncode,0,result.stdout+result.stderr)

    def test_chapters(self):
        d = json.loads((STUDY/"summary.json").read_bytes())
        def chapter(slug):
            return (ROOT/"chapters"/(slug+".qmd")).read_text()
        main = chapter("compact-generative-systems-and-residual-honesty")
        self.assertIn("../experiments/compression/compression.zip",main)
        self.assertEqual({m for m,t in d["baseline"].items() if t["links"]["passes"]},{"q4"})
        for m,t in d["baseline"].items():
            linked = t["links"]
            self.assertIn(f"| {t['full']['correct']} | {linked['correct']} | {t['short']['correct']} | "
                          f"{linked['token_saving'][1]:.1f}% | {linked['time_saving'][1]:.1f}% |",main)
        for n,t in d["long"].items():
            a,b = t["full"],t["extract-4"]
            self.assertIn(f"| {int(n):,} | {b['missing']} | {a['correct']} | {b['correct']} |",chapter("virtual-context-abi"))
        for t in d["cooperation"].values():
            self.assertIn(f"| {t['correct']} | {t['tokens']:,} | {t['ns']/1e9:.1f} |",
                          chapter("resource-economics-and-token-budgets"))
        for t in d["updates"].values():
            self.assertIn(f"| {t['selective']/1000:.1f} µs | {t['rebuild']/1000:.0f} µs |",
                          chapter("durable-semantic-memory-and-knowledge-lattices"))


if __name__=="__main__":
    unittest.main()
