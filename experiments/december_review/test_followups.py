"""Portable controls. No training, model access or third-party packages."""

import csv
import json
import subprocess
import sys
import unittest
from collections import Counter
from follow import gateway
from labels import labelled
from route_test import conflicts
from values import HERE, BASE, log, grade_values


class Followups(unittest.TestCase):
    def test_slot_contract(self):
        case = dict(query=list("wxyz"), options=["Room A", "B", "C", "D"])
        self.assertEqual(
            grade_values(case, "W = ROOM   A\nx=b\ny=Unknown\nz=D"), "ABED"
        )
        for fn in (grade_values, labelled):
            self.assertEqual(fn(case, "w=B\nw=B\nx=?\ny=ZZ"), "????")
        raw = "name=w, value=Room A\nname=x\nvalue=B"
        self.assertEqual(grade_values(case, raw), "????")
        self.assertEqual(labelled(case, raw), "AB??")

    def test_conflict(self):
        c = dict(query=["A"], rows=[("A", "1", "approved"), ("A", "2", "pending")])
        self.assertFalse(conflicts(c))
        c["rows"].append(("A", "2", "approved"))
        self.assertTrue(conflicts(c))
        self.assertTrue(all(conflicts(log((d, f, "fresh"))) for d, f, _ in BASE))

    def test_delivery(self):
        observed = json.loads((HERE / "agent.json").read_text())
        ok = observed["trace"]
        self.assertEqual(gateway(ok), observed["delivery"])
        self.assertEqual(gateway(ok, crash=True), ["ANSWER Pine"])
        for guard, trace, kwargs in [
            ("scope", ok, dict(allow=False)),
            ("revision", ok, dict(stale=True)),
            ("verify", ["READ draft", "ANSWER Pine"], {}),
        ]:
            self.assertFalse(gateway(trace, **kwargs))
            self.assertEqual(gateway(trace, skip=guard, **kwargs), ["ANSWER Pine"])
        self.assertEqual(len(gateway(ok, skip="once", crash=True)), 2)

    def test_retrain(self):
        fits = {}
        for line in (HERE / "retrain.jsonl").read_text().splitlines():
            r = json.loads(line)
            k = (r["width"], r["mode"], r["seed"])
            self.assertNotIn(k, fits)
            fits[k] = [int(r[s], 16).bit_count() for s in ("original", "new")]
        for width, totals in [(96, [1232, 1229]), (384, [1251, 1208])]:
            counts = [
                v for (w, mode, seed), v in fits.items() if w == width and mode == "fit"
            ]
            self.assertEqual(len(counts), 5)
            self.assertEqual(list(map(sum, zip(*counts))), totals)
            for (w, mode, seed), v in fits.items():
                if w == width and mode == "fit":
                    self.assertGreater(v[1] - fits[w, "1", seed][1], 0.05 * 512)

    def test_trigger(self):
        margins = Counter()
        with (HERE / "writers.csv").open() as f:
            for row in csv.DictReader(f):
                if row["width"] == "8" and row["pairs"] == "512":
                    sign = {"constant": -1, "confident": 1}.get(row["rule"], 0)
                    margins[row["length"]] += sign * int(row["correct"])
        self.assertEqual(margins, {"32": 306, "96": 584, "384": 142})

    def test_archives(self):
        for name, script, *args in [
            ("routes", "route_test.py"),
            ("value", "recount.py"),
            ("labels", "recount.py", "--labelled"),
        ]:
            out = subprocess.check_output(
                [sys.executable, "-BS", str(HERE / script), *args]
            )
            self.assertEqual(out, (HERE / (name + ".csv")).read_bytes())


if __name__ == "__main__":
    unittest.main()
