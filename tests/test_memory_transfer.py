"""Verify the published exercises and checks without torch, NumPy or hardware."""

import json
from pathlib import Path
import statistics
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "experiments/memory_transfer"


def checked(*args):
    return subprocess.run(
        [sys.executable, "-BS", *args],
        cwd=LAB,
        text=True,
        capture_output=True,
        timeout=60,
        check=True,
    ).stdout


def numeric_table(path, slug):
    text = path.read_text().split("{#" + slug + "}", 1)[1].split("\n## ", 1)[0]
    lines = [s for s in text.splitlines() if s.startswith("|")]
    return [
        [float(x.strip().replace(",", "")) for x in line.split("|")[2:-1]]
        for line in lines[2:]
    ]


class Transfer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            checked(
                "-c", "from audit import read; import json; print(json.dumps(read()))"
            )
        )

    def group(self, w, a):
        return [v for k, v in self.data["rows"].items() if k.startswith(f"{w}-{a}-")]

    def test_portable(self):
        self.assertEqual(checked("tables.py"), (LAB / "results.md").read_text())
        checked("-m", "unittest", "test_audit")

    def test_fusion(self):
        book = next((ROOT / "chapters").glob("replaceable-cognitive-substrates-*.qmd"))
        expected = [
            [sum(r["96"]["pairs"] for r in self.group(w, a)) for w in [96, 384]]
            for a in ("local", "memory", "mean", "fusion")
        ]
        expected.append(
            [
                sum(r["forced"]["memory"][0] for r in self.group(w, "fusion"))
                for w in [96, 384]
            ]
        )
        self.assertEqual(numeric_table(book, "write-admission"), expected)
        self.assertEqual(self.data["controls"]["96"]["matching"], [282, 0])

    def test_steps(self):
        g = self.group(384, "llg")
        expected = []
        for p in ("three", "random", "movement", "entropy", "margin", "six"):
            n, t, win, loss = map(sum, zip(*(r["route"][p] for r in g)))
            self.assertEqual(t, 4684 + win - loss)
            expected.append(
                [n, win, loss, round(statistics.median(r["timing"][p] for r in g), 1)]
            )
        self.assertEqual(
            numeric_table(ROOT / "inference/adaptive-inference.qmd", "motion-test"),
            expected,
        )

    def test_native(self):
        expected = []
        for b in [32, 8, 4]:
            h = self.data["hardware"][f"384-fusion-{b}"]
            expected.append([h["bytes"], round(h["us"], 2), h["flips"], h["correct"]])
            self.assertEqual(h["match"], 2048)
            if b == 8:
                self.assertEqual([h["repairs"], h["losses"]], [2, 2])
        self.assertEqual(
            numeric_table(
                ROOT / "inference/precision-and-quantization.qmd", "packed-head"
            ),
            expected,
        )
