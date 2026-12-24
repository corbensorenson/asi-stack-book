"""The public memory lesson can be audited without a training runtime."""

import gzip
import json
from pathlib import Path
import subprocess
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "experiments/geometric_memory"


class MemoryLesson(unittest.TestCase):
    def test_archive_and_tables(self):
        for cmd in (["audit.py"], ["-m", "unittest", "test_audit"], ["tables.py"]):
            output = subprocess.run(
                [sys.executable, "-BS", *cmd],
                cwd=LAB,
                capture_output=True,
                text=True,
                timeout=25,
            )
            self.assertEqual(output.returncode, 0, output.stderr)
        self.assertEqual(output.stdout, (LAB / "results.md").read_text())

    def test_repeated_weights_and_decisions(self):
        runs = json.loads(gzip.decompress((LAB / "records.json.gz").read_bytes()))[
            "runs"
        ]

        def lookup(arm, seed):
            return next(r for r in runs if (r["arm"], r["seed"]) == (arm, seed))

        first = lookup("delta", 41)
        second = json.loads((LAB / "repeat.json").read_bytes())
        for r in (first, second):
            del r["train_s"], r["scores"]["ms32"], r["scores"]["ms128"]
        self.assertEqual(first, second)
        fold = json.loads((LAB / "folded.json").read_text())
        self.assertEqual(fold["weights"], lookup("vector", 17)["weights"])
        self.assertEqual((fold["count"], fold["flips"]), (2048, 0))
        self.assertLess(fold["max_logit_error"], 6e-6)

    def test_published_comparison(self):
        book = next(
            (ROOT / "chapters").glob("replaceable-cognitive-substrates-*.qmd")
        ).read_text()
        section = book.split("{#paired-memory}", 1)[1].split("\n## ", 1)[0]
        rows = [
            line.split("|")[2:-1]
            for line in section.splitlines()
            if line.startswith("| ")
        ][1:]
        runs = json.loads((LAB / "scores.json").read_text())["runs"]
        order = "window gpt loop sphere add delta vector relax spin select local integrated".split()
        self.assertEqual(
            [[int(n) for n in row] for row in rows],
            [[r["both128"] for r in runs[arm]] for arm in order],
        )
        self.assertIn("−9.83 points", section)
        self.assertIn("36 of 1,536", section)
        self.assertIn("#fixed-state-check", section)
        for path in [
            ROOT / "inference/attention-and-state.qmd",
            next(
                (ROOT / "editions/reader_manuscript/current/chapters").glob(
                    "unit-19-*.qmd"
                )
            ),
        ]:
            self.assertIn("#paired-memory", path.read_text())
