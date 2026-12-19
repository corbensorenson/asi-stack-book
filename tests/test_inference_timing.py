"""Recompute the Fast Generation teaching tables without running a server."""
import json
import math
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHAPTER = (ROOT / "chapters/fast-generation-architectures.qmd").read_text()


def table(section, heading):
    """Read one simple pipe table in the section with the given explicit anchor."""
    body = CHAPTER.split("{#" + section + "}", 1)[1].split("\n##", 1)[0]
    lines = body[body.index("| " + heading + " |"):].split("\n\n", 1)[0].splitlines()
    return [[field.strip() for field in line.split("|")[1:-1]] for line in lines]


class InferenceTiming(unittest.TestCase):
    def test_archived_deadlines(self):
        rows = json.loads((ROOT / "experiments/dory_serving_depth/results.json").read_bytes())["trials"]
        self.assertEqual(len(rows), 72)
        header, _, *reported = table("dory-deadline-replay", "Task and loop count")
        self.assertEqual(header[1:], ["2 s", "2.5 s", "3 s"])
        expected = []
        for name, key in (("Lookup", "lookup"), ("Balance", "reconciliation")):
            for depth in (1, 2, 4):
                trials = [r for r in rows if r["workload"] == key and r["depth"] == depth]
                self.assertEqual(len({r["id"] for r in trials}), 12)
                self.assertTrue(all(math.isfinite(r["seconds"]) and r["seconds"] > 0 for r in trials))
                cells = [f"{name} · {depth}"]
                for deadline in (2, 2.5, 3):
                    returned = [r for r in trials if r["answer"] is not None and r["seconds"] <= deadline]
                    correct = sum(r["answer"].strip() == r["expected"] for r in returned)
                    cells.append(f"{len(returned)} / {correct}")
                expected.append(cells)
        self.assertEqual(reported, expected)

    def test_two_clocks(self):
        _, _, *events = table("stream-clocks", "Event or count")
        _, _, benchmark, delivery, reader, automation = table("stream-clocks", "Question")
        visible_total = 100
        for column in (1, 2):
            first, visible, burst, last, close, usage = [
                int(row[column].removesuffix(" ms").replace(",", "")) for row in events
            ]
            self.assertTrue(0 <= first <= visible < last <= close)
            for row, count, span in ((benchmark, usage - 1, close - first),
                                     (delivery, visible_total - burst, last - visible)):
                numerator, seconds, rate = map(float, re.findall(r"[0-9.]+", row[column]))
                self.assertEqual((numerator, seconds), (count, span / 1000))
                self.assertAlmostEqual(rate, count * 1000 / span)
            self.assertEqual(reader[column].strip("*"), f"{last / 1000:.2f} s")
            self.assertEqual(automation[column].strip("*"), f"{close / 1000:.2f} s")


if __name__ == "__main__":
    unittest.main()
