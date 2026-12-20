"""Keep both the reading path and the inspection tool tied to the observations."""
from contextlib import redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import unittest
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.course_lab import learning as lab


class Learning(unittest.TestCase):
    def setUp(self):
        self.saved = json.loads(lab.DATA.read_bytes())
        self.lesson = (ROOT / "training/experimental-training-science.qmd").read_text()

    def test_viewer_and_static_table(self):
        points = json.loads(self.lesson.split("const journeys = ", 1)[1].split(";", 1)[0])
        rows = lab.rail.partition()["validation"]
        self.assertEqual(len(points), 27)
        for i, (prompt, target, series) in enumerate(points):
            self.assertEqual(prompt, " ".join(rows[i]))
            self.assertTrue(lab.rail.accepts(rows[i], target))
            self.assertEqual(series, [[lab.rail.VOCAB[r["tokens"][i]], r["p"][i]]
                                      for r in self.saved["panel"]["observations"]])
        with redirect_stdout(io.StringIO()):
            report = lab.recount(self.saved)
        for line in report:
            cells = list(map(str, line)) + ["—"]*(7-len(line))
            self.assertIn("| "+" | ".join(cells)+" |", self.lesson)

    def test_corruptions(self):
        for corrupt in (lambda d: d["panel"]["observations"].pop(),
                        lambda d: d["panel"]["observations"][0]["p"].pop(),
                        lambda d: d["cache"]["detached"].update(prefix=.1),
                        lambda d: d.update(mixing=[0, 0])):
            data = deepcopy(self.saved)
            corrupt(data)
            with self.assertRaises(ValueError), redirect_stdout(io.StringIO()):
                lab.recount(data)
