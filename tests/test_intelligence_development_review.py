"""An exact test of the two review laws. No estimated frequency tolerance."""
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations, permutations
from math import inf, nextafter
from pathlib import Path
import unittest

LAB = Path(__file__).resolve().parents[1] / "experiments/intelligence_development"
SPEC = spec_from_file_location("review_law", LAB / "oversight_v2.py")
law = module_from_spec(SPEC)
SPEC.loader.exec_module(law)


def fixture(order, u):
    rows = [[0.0] * 5 for _ in range(10)]
    for position, item in enumerate(order, 1):
        rows[item][1] = position / 10
    rows[0][1] = u
    return rows


class ReviewLaws(unittest.TestCase):
    def test_shared_ranking(self):
        for high in permutations((1, 2, 3)):
            wins = []
            for positions in combinations(range(9), 3):
                marked, ordinary = iter(high), iter([8, 6, 9, 4, 7, 5])
                order = [next(marked if i in positions else ordinary) for i in range(9)]
                rows = fixture(order, 0)
                shared = law.original("mixed", rows)
                self.assertEqual(shared[:3], [0, *high[:2]])
                if shared[-1] == high[2]:
                    wins.append(positions)
                self.assertEqual(law.review("targeted", rows), [0, 1, 2, 3])
                self.assertEqual(law.review("lottery", rows), [0, *order[:3]])
                self.assertEqual(law.review("mixed", rows)[:3], shared[:3])
            self.assertEqual(wins, [(0, 1, 2)])

    def assert_uniform(self, selector):
        for a, b, last in permutations((1, 2, 3)):
            order = [8, a, 4, b, 9, 6, 5, last, 7]
            winners = []
            for k in range(7):
                selected = selector("mixed", fixture(order, (k + 0.5) / 7))
                self.assertEqual(selected[:3], [0, a, b])
                self.assertEqual(len(set(selected)), 4)
                self.assertEqual(len(selected), 4)
                winners.append(selected[-1])
            self.assertEqual(winners, [last, 4, 5, 6, 7, 8, 9])

    def test_every_bucket(self):
        self.assert_uniform(law.review)

    def test_faults(self):
        def skip_first(policy, rows):
            rows[0][1] = max(rows[0][1], 1.5 / 7)
            return law.review(policy, rows)

        for selector in (law.original, skip_first):
            with self.assertRaises(AssertionError):
                self.assert_uniform(selector)

    def test_float_edges(self):
        order = [4, 2, 1, 5, 7, 3, 6, 8, 9]
        points = [0, nextafter(1, 0)]
        for k in range(1, 7):
            points.extend([nextafter(k / 7, 0), k / 7, nextafter(k / 7, 1)])
        for u in points:
            # Compare to the six thresholds after binary64 multiplication.
            index = sum(u * 7 >= k for k in range(1, 7))
            self.assertEqual(law.review("mixed", fixture(order, u)), [0, 2, 1, 3 + index])
        for bad in (1, True, -0.1, inf, float("nan"), "0.4", None):
            with self.assertRaises(ValueError):
                law.review("mixed", fixture(order, bad))

