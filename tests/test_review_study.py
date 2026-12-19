"""Public replay integrity, including the exact bytes a reader downloads."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT/"experiments/review_study"


class PublicStudy(unittest.TestCase):
    def test_archive_in_isolation(self):
        with TemporaryDirectory() as folder, ZipFile(STUDY/"review-study.zip") as upload:
            members = {str(p.relative_to(STUDY)) for p in STUDY.rglob("*")
                       if p.is_file() and p.suffix in {".md",".py",".json",".csv",".jsonl"}}
            self.assertEqual(len(members), 19)
            self.assertCountEqual(upload.namelist(), members)
            for name in members:
                data = (STUDY/name).read_bytes()
                self.assertEqual(upload.getinfo(name).file_size, len(data))
                self.assertEqual(upload.read(name), data)
                p = Path(folder)/name
                p.parent.mkdir(exist_ok=True,parents=True)
                p.write_bytes(data)
            for script in ("score.py","report.py","test_study.py"):
                proc = subprocess.run([sys.executable,"-B","-S",script], cwd=folder,
                                      capture_output=True, text=True, timeout=30)
                self.assertEqual(proc.returncode,0,proc.stdout+proc.stderr)

    def test_chapter_counts(self):
        data = json.loads((STUDY/"summary.json").read_bytes())["test"]
        names = ["q4","g12","e2","e4"]
        self.assertEqual(sum(b["raw_calls"] for b in data.values()),1392)
        chapters = json.loads((ROOT/"products/knowledge_graph_routes.json").read_bytes())["exercises"]
        self.assertEqual(len(chapters),4)
        for record in chapters:
            anchor = record["anchor"]+"-observed"
            source = (ROOT/"chapters"/(record["chapter"]+".qmd")).read_text()
            self.assertEqual(source.count("{#"+anchor+"}"),1)
            section = source.split("{#"+anchor+"}",1)[1].split("\n#",1)[0]
            self.assertIn("#review-study)",section)
            arms = {
                "review-memory": ["memory.clean","memory.write","memory.delete","memory.reset"],
                "review-intent": ["job.correct","job.wrong","job.restore"],
                "review-learning": ["examples.tied_same","examples.tied_cross","examples.varied_same","examples.varied_cross"],
                "review-cost": ["full","compact","after","before"],
            }[record["anchor"]]
            for arm in arms:
                counts = [data[m]["arms"][arm]["correct"] for m in names]
                self.assertIn("| " + " | ".join(map(str,counts)) + " |",section,arm)


if __name__ == "__main__":
    unittest.main()
