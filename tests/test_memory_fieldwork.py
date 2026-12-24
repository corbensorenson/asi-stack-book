"""Rebuild the memory lab and compare the manuscript with the saved choices."""

import gzip
import json
from pathlib import Path
import statistics
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "experiments/memory_fieldwork"


def run(*args):
    return subprocess.run(
        [sys.executable, "-BS", *args],
        cwd=LAB,
        text=True,
        check=True,
        capture_output=True,
        timeout=60,
    ).stdout


def lesson(path, slug):
    chunk = next(ROOT.glob(path)).read_text().split("{#" + slug + "}", 1)[1]
    return chunk.split("\n## ", 1)[0].split("\n### ", 1)[0]


def table(text):
    lines = [line for line in text.splitlines() if line.startswith("|")]
    return [
        [float(x.strip().replace(",", "")) for x in line.split("|")[2:-1]]
        for line in lines[2:]
    ]


class MemoryFieldwork(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(
            gzip.decompress((LAB / "observations.json.gz").read_bytes())
        )
        cls.keys = json.loads(
            run(
                "-c",
                "from bench import case,answer,serial; from evidence import ALL;print(serial([[*k,answer(case(*k)),case(*k)['slot']]for k in ALL]))",
            )
        )
        cls.gold = {(d, f, v): answer for d, f, v, answer, _ in cls.keys}
        cls.slots = {(d, f): slot for d, f, v, _, slot in cls.keys if v == "base"}
        cls.q = {tuple(z["key"]): z for z in cls.data["q4"] if "key" in z}

    def test_portable(self):
        run("-m", "unittest", "test_evidence")
        self.assertEqual(run("tables.py"), (LAB / "results.md").read_text())

    def test_handoffs(self):
        page = lesson("chapters/durable-semantic-memory-*.qmd", "field-memory")
        records = []
        for arm in ["recent", "lexical", "full", "structured", "hybrid"]:
            cols = [(k, self.q[*k, arm]) for k in self.gold if k[2] == "base"]
            current = sum(
                len(set(z["selected"]) & set(self.q[*k, "structured"]["selected"]))
                for k, z in cols
            )
            right = sum(p == g for k, z in cols for p, g in zip(z["out"], self.gold[k]))
            records.append([current, right])
        self.assertEqual(table(page), records)
        total = sum(
            p == g
            for k in self.gold
            for p, g in zip(self.q[*k, "full"]["out"], self.gold[k])
        )
        self.assertIn(f"{total} of 1,000", page)
        self.assertEqual(len(self.slots), 25)
        both = flips = 0
        for key, i in self.slots.items():
            before, after = [
                self.q[*key, v, "full"]["out"][i] for v in ("base", "accept")
            ]
            flips += before != after
            both += (
                before == self.gold[*key, "base"][i]
                and after == self.gold[*key, "accept"][i]
            )
        self.assertEqual((flips, both), (4, 0))

    def test_procedure(self):
        page = lesson("chapters/procedural-memory-*.qmd", "restart-rule")
        rows = []
        for arm in ("none", "transcript", "retrieve", "procedure", "shuffle"):
            pairs = [
                (p, g)
                for z in self.data["cold"]
                if z.get("key", [None])[-1] == arm
                for p, g in zip(z["out"], self.gold[*z["key"][:2], "base"])
            ]
            self.assertEqual(len(pairs), 100)
            rows.append(
                [
                    sum(p == g for p, g in pairs),
                    sum(p != g and p != "E" for p, g in pairs),
                    sum(p != g and p == "E" for p, g in pairs),
                ]
            )
        self.assertEqual(table(page), rows)

    def test_switches(self):
        page = lesson("inference/adaptive-inference.qmd", "second-reading")
        flags = [z["trigger"] for z in self.data["q4"] if "trigger" in z]
        self.assertEqual(len(flags), 25)
        pairs = [
            (x, y, g)
            for d, f, yes in flags
            if yes
            for x, y, g in zip(
                self.q[d, f, "base", "lexical"]["out"],
                self.q[d, f, "base", "full"]["out"],
                self.gold[d, f, "base"],
            )
        ]
        repairs = sum(x != g == y for x, y, g in pairs)
        losses = sum(x == g != y for x, y, g in pairs)
        rows = table(page)
        self.assertEqual(
            rows[1][:4],
            [len(pairs) // 4, repairs, losses, rows[0][3] + repairs - losses],
        )
        self.assertEqual(
            rows,
            [
                [0, 0, 0, 39, 37.2],
                [11, 3, 5, 37, 60.6],
                [11, 5, 5, 39, 59.8],
                [25, 15, 9, 45, 89.6],
            ],
        )

    def test_cache(self):
        page = lesson("inference/attention-and-state.qmd", "cache-fieldwork")
        group = [z for z in self.data["kv"][1:] if z["size"] == 1024]
        self.assertEqual(len(group), 20)
        answers = [{r["arm"]: r for r in z["arms"]} for z in group]
        golden = "".join(self.gold[tuple(z["case"])] for z in group)
        before = "".join(row["ordinary"]["out"] for row in answers)
        expected = []
        for a in ("ordinary", "eight", "four", "rolling", "pins", "mixed"):
            after = "".join(row[a]["out"] for row in answers)
            right = sum(x == y for x, y in zip(after, golden))
            fixed = sum(x != g == y for x, g, y in zip(before, golden, after))
            broken = sum(x == g != y for x, g, y in zip(before, golden, after))
            size = statistics.median(row[a]["before"] for row in answers) / 2**20
            expected.append([size, right, fixed, broken])
        self.assertEqual(table(page), expected)

    def test_movement_and_destination(self):
        single = self.data["extra"][1:]
        ranked = sorted(single, key=lambda r: -r["motion"])

        def hit(r, arm):
            d, f = r["d"], r["f"]
            return r[arm]["out"] == self.gold[d, f, "base"][self.slots[d, f]]

        self.assertEqual(len(ranked), 25)
        self.assertTrue(
            all(not hit(r, "full") and hit(r, "structured") for r in ranked[:5])
        )
        self.assertEqual(
            [sum(hit(r, a) for r in ranked) for a in ("full", "structured")], [8, 18]
        )

        def cost(rows, arm):
            return sum(r[arm]["prep"] + r[arm]["ns"] for r in rows)

        switch = (
            cost(single, "full")
            + sum(r["motion_ns"] for r in single)
            + cost(ranked[:5], "structured")
        )
        page = lesson("inference/adaptive-inference.qmd", "second-reading")
        self.assertIn(f"13 right in {round(switch / 1e9)} seconds", page)
        self.assertIn(
            f"18 right in {round(cost(single, 'structured') / 1e9)} seconds", page
        )

    def test_paired_models(self):
        page = lesson("chapters/durable-semantic-memory-*.qmd", "field-memory")
        for model in ["q4", "e2", "e4", "g12"]:
            result = []
            for arm in ["structured", "hybrid"]:
                outcomes = []
                for z in self.data[model]:
                    if "key" not in z:
                        continue
                    d, f, v, a = z["key"]
                    if a == arm and f <= 2 and v in ("base", "other"):
                        outcomes.extend(
                            x == y for x, y in zip(z["out"], self.gold[d, f, v])
                        )
                self.assertEqual(len(outcomes), 80)
                result.append(sum(outcomes))
            self.assertIn(f"{result[0]} to {result[1]}", " ".join(page.split()))
