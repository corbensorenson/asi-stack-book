"""Verify both registered experiments without model libraries or access to the raw corpora."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/"experiments/inference_research"
PIN = {
    "precision":("4d7ae5e58a07ebc2292d026b90531a13c92d339462f6c6275388887192a805e3",
                 "1d611f62db7ecacff33d0c6b225626bec97a9fec861d04af4523877b53beb70c"),
    "residency":("6900cb3e89a599e6c42bc7f4e7b8d6a29d5a555e3b5e07e7e6a4b6ebd0fe54d8",
                 "f164ba80b27934ac6ae83d25a5f882a5705d1b683cab89edebccfb134a8aad50")
}


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def validate(folder):
    reg,outcome = PIN[folder.name]
    if digest(folder/"registration.sha256")!=reg or digest(folder/"evidence/results.json")!=outcome:
        raise ValueError("Changed protocol or outcome")
    for listing in ("registration.sha256","outcome.sha256"):
        for record in (folder/listing).read_text().splitlines():
            expected,file = record.split("  ")
            if digest(folder/file)!=expected:
                raise ValueError("Frozen record changed")
    if {f.name for f in (folder/"evidence").iterdir()}!={
            "results.json","cases.bin.gz" if folder.name=="precision" else "requests.csv.gz"}:
        raise ValueError("Extra or missing attempt")


def run_audit(folder):
    return subprocess.run([sys.executable,"-ISB","audit.py"],cwd=folder,
                          capture_output=True,text=True,timeout=45)


class StudyChecks(unittest.TestCase):
    def test_independent_recounts(self):
        for name in PIN:
            validate(BASE/name)
            result = run_audit(BASE/name)
            self.assertEqual(result.returncode,0,result.stderr)

    def test_reject_amended_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in PIN:
                folder = Path(tmp)/name
                shutil.copytree(BASE/name,folder,ignore=shutil.ignore_patterns("__pycache__"))
                validate(folder)
                for path in ["protocol.md","development.md","dev.json","study.py",
                             "independent.py","evidence/results.json","registration.sha256"]:
                    p = folder/path
                    original = p.read_bytes()
                    p.write_bytes(original[:-10])
                    with self.assertRaises(ValueError):
                        validate(folder)
                    p.write_bytes(original)
                (folder/"evidence/retry").touch()
                with self.assertRaises(ValueError):
                    validate(folder)
                (folder/"evidence/retry").unlink()
                # Even a newly hashed record must not launder a fabricated effect.
                p = folder/"evidence/results.json"
                old = digest(p)
                s = json.loads(p.read_bytes())
                if name=="precision":
                    s["pooled"]["two"]["correct"]+=1
                else:
                    s["cells"]["conversation-512"]["gate"]=True
                p.write_text(json.dumps(s))
                manifest = folder/"outcome.sha256"
                manifest.write_text(manifest.read_text().replace(old,digest(p)))
                self.assertNotEqual(run_audit(folder).returncode,0)

    def test_precision_table(self):
        d = BASE/"precision"
        s = json.loads((d/"evidence/results.json").read_bytes())
        lesson = (ROOT/"inference/precision-and-quantization.qmd").read_text()
        for arm in s["pooled"].values():
            self.assertIn(" | ".join(f"{arm[k]:,}" for k in ("switched","repairs","harm","correct"))+" |",lesson)
        self.assertIn(f"{s['contrast']['points']:.3f} percentage point",lesson)
        self.assertIn(f"{s['contrast']['diff']:,} additional correct",lesson)
        for n in s["contrast"]["interval"]:
            self.assertIn(f"{n:.3f}",lesson)
        for seed in (17,29,43):
            diff = sum(r["arms"]["two"]["correct"]-r["arms"]["gap"]["correct"]
                       for r in s["rows"] if r["seed"]==seed)
            self.assertIn(str(diff),lesson)
        timings = [list(map(int,row.split())) for row in (d/"profile.txt").read_text().splitlines()[1:]]
        self.assertEqual(len(timings),8)
        for col in zip(*timings,strict=True):
            self.assertIn(f"{statistics.median(col)/1e6:.2f} ms",lesson)

    def test_residency_table(self):
        d = BASE/"residency"
        s = json.loads((d/"evidence/results.json").read_bytes())
        lesson = (ROOT/"inference/memory-and-reuse.qmd").read_text()
        for arm in ("none-0","lru-0","cap-2","step-2","ghost-1","grow-1"):
            nums = []
            for data in s["cells"].values():
                r = data["arms"][arm]
                x = 100*(r["hits"]-.25*r["writes"])/r["eligible"]
                nums.append(f"{x:.2f}".replace("-","−") if x else "0")
            self.assertIn(" | ".join(nums)+" |",lesson)
        for row in s["cells"].values():
            delta = row["contrast"]["net_points"]
            self.assertIn(f"{delta:.3f}".replace("-","−"),lesson)
            self.assertFalse(row["gate"])
        a = s["cells"]["conversation-4096"]["arms"]
        hits,cost = [a["grow-1"][k]-a["ghost-1"][k] for k in ("hits","writes")]
        self.assertIn(f"{hits}/{cost}",lesson)
        self.assertIn(f"{hits/cost:.3f}",lesson)

    def test_research_downloads(self):
        import yaml
        sys.path.insert(0,str(ROOT/"scripts"))
        from build_tested_site_bundle import PUBLIC_COPIES
        resources = yaml.safe_load((ROOT/"_quarto.yml").read_text())["project"]["resources"]
        prose = (ROOT/"inference/experimental-inference.qmd").read_text()
        docs = {n for n in re.findall(r'\(\.\./(experiments/inference_research/[^)]+)\)',prose)}
        self.assertEqual(len(docs),32)
        for source in (PUBLIC_COPIES,resources):
            self.assertEqual(docs,{n for n in source if n.startswith("experiments/inference_research/")})
        for name in docs:
            self.assertTrue((ROOT/name).is_file())
            if site:=os.environ.get("INFERENCE_SITE"):
                self.assertEqual(digest(ROOT/name),digest(Path(site)/name),name)


if __name__=="__main__":
    unittest.main()
