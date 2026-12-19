"""Check assignment and scoring materials. No participants or responses."""
from collections import Counter
from itertools import permutations
from pathlib import Path
import re
import unittest

PACKET = (Path(__file__).resolve().parents[1] / "docs/reviews/transfer_facilitator.md").read_text()


class PilotMaterials(unittest.TestCase):
    def test_each_audience(self):
        cards = []
        shift = str.maketrans("ABC", "BCA")
        for order, families in re.findall(r"^\| ([BLK]{3}) \| ([ABC]{3}) \|$", PACKET, re.M):
            cards.extend([(order, families), (order, families.translate(shift))])
        self.assertEqual(Counter(order for order, _ in cards),
                         Counter({"".join(p): 2 for p in permutations("BLK")}))
        self.assertEqual(Counter(pair for order, families in cards for pair in zip(order, families)),
                         Counter({(a, f): 4 for a in "BLK" for f in "ABC"}))
        for i in range(3):
            self.assertEqual(Counter(f[i] for _, f in cards), Counter(A=4, B=4, C=4))

    def test_key(self):
        cases = re.findall(r"^\| ([ABC]) \| ([^|]+) \| ([^|]+) \|$", PACKET, re.M)
        self.assertEqual([case[0] for case in cases], list("ABC"))
        words = {"two": 2, "three": 3, "four": 4}
        for family, first, later in cases:
            for when, problem in (("first", first), ("later", later)):
                size, ordinary, candidate, processed = map(int, re.findall(r"\d+", problem))
                minimum = ordinary + words[problem.split()[-2]]
                action = "Keep" if candidate < minimum else "Switch"
                self.assertIn(f"| {family} {when} | {action} | {ordinary}/{size} and "
                              f"{candidate}/{size} | {minimum} | {size - processed} |", PACKET)
