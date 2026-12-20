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
from experiments.course_lab import learning as lab  # noqa: E402 - tests also run from tests/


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
            self.assertEqual(
                series,
                [
                    [lab.rail.VOCAB[r["tokens"][i]], r["p"][i]]
                    for r in self.saved["panel"]["observations"]
                ],
            )
        with redirect_stdout(io.StringIO()):
            report = lab.recount(self.saved)
        for line in report:
            cells = list(map(str, line)) + ["—"] * (7 - len(line))
            self.assertIn("| " + " | ".join(cells) + " |", self.lesson)

    def test_corruptions(self):
        for corrupt in (
            lambda d: d["panel"]["observations"].pop(),
            lambda d: d["panel"]["observations"][0]["p"].pop(),
            lambda d: d["cache"]["detached"].update(prefix=0.1),
            lambda d: d.update(mixing=[0, 0]),
        ):
            data = deepcopy(self.saved)
            corrupt(data)
            with self.assertRaises(ValueError), redirect_stdout(io.StringIO()):
                lab.recount(data)

    def test_decisions(self):
        from itertools import permutations
        import math

        angles = {"ABC", "BCA", "CAB"}
        words = ["".join(t) for t in permutations("ABC")]
        for i in range(3):
            for token in "ABC":
                self.assertEqual(sorted(w in angles for w in words if w[i] == token), [False, True])
        self.assertEqual(len({w[:2] for w in words}), 6)
        self.assertEqual(lab.route_ceiling(), (64, 41, 135, 64))
        lesson = (ROOT / "training/reinforcement-learning-and-reasoning.qmd").read_text()
        for i in (1, 2, 3):
            cells = " | ".join(f"{v:.3f}" for v in lab.platform(i).values())
            self.assertIn(f"| {i * 25}% | {cells} |", lesson)

        def value(z, delayed):
            p = 1 / (1 + math.exp(-z))
            arm = lab.platform(3)
            return (1 - p) * arm["skip"] + p * arm["follow"] if delayed else -0.1 * p

        for delayed, exact in ((True, 0.03125), (False, -0.025)):
            h = 1e-5
            self.assertAlmostEqual((value(h, delayed) - value(-h, delayed)) / (2 * h), exact)
        self.assertIsNone(lab.cropping("7", False)[2])
        self.assertIsNone(lab.cropping("missing", True)[2])
        self.assertEqual(lab.cropping("7", True), ((0.25, True), (1, False), (0.5, True)))

    def test_paired_cells(self):
        recipes = self.saved["recipes"]
        for line in lab.recipe_table(recipes):
            self.assertIn(line, self.lesson)
        stats = [
            tuple(c[k] for k in ("better", "tied", "worse", "gained", "lost"))
            for _, _, c in lab.compare_pairs(recipes)
        ]
        self.assertEqual(
            stats, [(1, 6, 17, 11, 41), (4, 12, 8, 8, 10), (0, 13, 11, 3, 23), (6, 12, 6, 13, 15)]
        )
        damaged = dict(recipes)
        damaged.popitem()
        with self.assertRaises(ValueError):
            lab.scores(damaged)
        damaged = deepcopy(recipes)
        next(iter(damaged.values())).pop()
        with self.assertRaises(ValueError):
            lab.scores(damaged)

    def test_reviewer_exercise(self):
        expected = [(3, 4, 3, 2), (5, 5, 1, 1), (5, 6, 2, 1), (7, 6, 1, 2)]
        for ((level, seconds), (a, b)), row in zip(lab.REVIEW.items(), expected, strict=True):
            self.assertIn(f"| {level} | {seconds} | `{a}` | `{b}` |", self.lesson)
            result = lab.reviewers(a, b)
            self.assertEqual(
                tuple(result[k] for k in ("alone", "assisted", "rescued", "lost")), row
            )
        with self.assertRaises(ValueError):
            lab.reviewers("1011111", "11110110")
