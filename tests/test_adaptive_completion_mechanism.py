"""Independent checks of the E11 attribution using the same Reader positions."""
from collections import Counter
from itertools import chain
import json
from pathlib import Path
from statistics import mean
import sys
import unittest

HERE = Path(__file__).resolve().parents[1] / "experiments/adaptive_completion"
sys.path.insert(0, str(HERE))
import mechanism as m


class Attribution(unittest.TestCase):
    def test_table_switches(self):
        old = {"da": "data", "every:da": "date"}
        new = {"da": "daily", "every:da": "day", "some:da": "data"}
        queries = [("every", "da"), ("some", "da"), ("", "da"), ("", "xx")]
        self.assertEqual({k: m.predict(v, queries) for k, v in m.switches(old, new).items()}, {
            "fixed": ["date", "data", "data", None],
            "pairs": ["day", "data", "data", None],
            "prefix": ["date", "daily", "daily", None],
            "full": ["day", "data", "daily", None],
        })

    def test_shuffle_preserves_possible_lookups(self):
        sample = [["a", "date"], ["", "dark"], ["a", "dawn"], ["the", "time"]]
        altered = [m.shuffle(sample, i) for i in range(12)]
        self.assertTrue(any(s != sample for s in altered))
        for s in altered:
            self.assertEqual(m.e.queries(s), m.e.queries(sample))
            self.assertEqual(Counter(w for _, w in s), Counter(w for _, w in sample))
            self.assertEqual(s[-1], ["the", "time"])

    def test_reconstruct_switches_and_omissions(self):
        saved = json.loads((HERE / "mechanism.json").read_bytes())
        units = list(m.e.corpus())
        base = list(chain.from_iterable(units[:4]))
        full = list(chain.from_iterable(units[:12]))
        rows = list(chain.from_iterable(units[21:]))
        q = m.e.queries(rows)
        # Recover pair presence by membership alone. No use of the switch code.
        results = {}
        for name, pairs, fallback in (("fixed", base, base), ("prefix", base, full),
                                      ("pairs", full, base), ("full", full, full)):
            present = set(m.e.queries(pairs))
            answers = [p if key[0] and key in present else f for key, p, f in zip(
                q, m.reference(pairs, q, 1), m.reference(fallback, q, 0), strict=True)]
            start = 0
            results[name] = []
            for number, unit in enumerate(units[21:], 22):
                hits = sum(y == word for y, (_, word) in zip(
                    answers[start:start+len(unit)], unit, strict=True))
                self.assertEqual(hits, saved["scores"][name][str(number)]["correct"])
                results[name].append(hits)
                start += len(unit)
        self.assertEqual(len(saved["permutations"]), 12)
        for seed, row in enumerate(saved["permutations"]):
            self.assertEqual(row["seed"], seed)
            deltas = [100*(a-b)/len(unit) for a, b, unit in zip(
                results["full"], row["correct"], units[21:], strict=True)]
            omissions = [mean(v for i, v in enumerate(deltas) if i != j) for j in range(5)]
            self.assertEqual([round(f(omissions), 6) for f in (min, max)],
                             row["full_minus_shuffle"]["omit_pp"])
            self.assertEqual(min(omissions) > 0, row["full_minus_shuffle"]["positive_with_omissions"])


if __name__ == "__main__":
    unittest.main()
