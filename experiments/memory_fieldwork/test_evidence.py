"""Check the portable exercise, retained rows and rejection controls."""

from copy import deepcopy
import json
import unittest

from bench import case, request, VARIANTS, serial, route, direct, code_answer
from evidence import (
    ALL,
    BASE,
    FAMILIES,
    GATE,
    PRIOR,
    TREE,
    grade,
    git_gold,
    read,
    verify,
    phase_data,
    verify_kv,
    verify_extra,
    check_logits,
    expected,
)
from play import items, tasks, evaluate
from tables import visibility, rows_for, changes, policy


class Workload(unittest.TestCase):
    def test_panel(self):
        self.assertEqual((len(FAMILIES), len(ALL)), (25, 250))
        dev = {
            request(case(d, 0, v), "full", GATE)[0] for d in range(5) for v in VARIANTS
        }
        held = {request(case(*k), "full", GATE)[0] for k in ALL}
        self.assertEqual((len(dev), len(held), len(dev & held)), (50, 250, 0))
        for f in range(6):
            for d in range(5):
                original = case(d, f, "base")
                for v in VARIANTS:
                    c = case(d, f, v)
                    self.assertEqual(original["query"], c["query"])
                    self.assertEqual(original["options"], c["options"])
                    diff = [
                        i
                        for i, (x, y) in enumerate(zip(grade(original), grade(c)))
                        if x != y
                    ]
                    self.assertEqual(
                        diff, [c["slot"]] if v in ("accept", "refuse") else []
                    )
                    self.assertEqual(grade(c), direct(c, route(c, "structured", GATE)))
                    self.assertEqual(grade(c), code_answer(c, PRIOR[str(d)]["rules"]))

    def test_git(self):
        self.assertEqual(len(TREE), 9)
        for i, row in enumerate(TREE):
            before, after = git_gold(i, 0), git_gold(i, 1)
            self.assertCountEqual(
                list(zip(before, after)),
                [("N", "Y"), ("Y", "N"), ("N", "N"), ("Y", "Y")],
            )
            self.assertEqual(
                after, "".join("Y" if x in row["after"] else "N" for x in row["keys"])
            )

    def test_reader(self):
        for panel, n in (("practice", 5), ("git", 18), ("long", 250), ("hybrid", 25)):
            prompts = items(panel)
            self.assertEqual(len(prompts), n)
            lines = [
                serial(dict(id=p["id"], answer=gold))
                for p, (_, gold, _) in zip(prompts, tasks(panel), strict=True)
            ]
            self.assertEqual(evaluate(panel, reversed(lines))["perfect"], n)
        wrong = json.loads(lines[0])
        wrong["answer"] = "ZZZZ"
        for bad in [lines[1:], lines + [lines[0]], [json.dumps(wrong)] + lines[1:]]:
            with self.assertRaises(ValueError):
                evaluate(panel, bad)
        wrong["answer"] = "AAAA" if json.loads(lines[0])["answer"] != "AAAA" else "BBBB"
        with_wrong = evaluate("hybrid", [serial(wrong)] + lines[1:])
        self.assertLess(with_wrong["correct"], 100)
        self.assertEqual(with_wrong["perfect"], 24)
        with self.assertRaises(ValueError):
            evaluate("structured", lines)

    def test_losses(self):
        self.assertEqual(changes("ABC", "BAB", "BBC"), [1, 2])
        first = dict(out="AB", ns=500000000, prep=200000000)
        second = dict(out="CD", ns=300000000)
        self.assertEqual(
            policy([first], [second], [True], "AD"), [1, 1, 1, 1, 1.0, 0.0]
        )


class Records(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = read()
        cls.runs = verify(cls.data)

    def test_completeness(self):
        for phase, rows in self.runs.items():
            self.assertEqual(set(rows), expected(phase))
        self.assertEqual(
            visibility(rows_for(self.runs["q4"], BASE, "structured"))[::2], [88, 0, 12]
        )

    def test_edited_menu(self):
        z = deepcopy(self.data["dev"][1])
        z["out"] = ("A" if z["out"][0] != "A" else "B") + z["out"][1:]
        with self.assertRaisesRegex(ValueError, "decoded"):
            check_logits(z)

    def test_substitution(self):
        data = self.data
        dev = deepcopy(data["dev"])
        dev[1]["prompt"] = dev[2]["prompt"]
        with self.assertRaisesRegex(ValueError, "wrong input"):
            phase_data("dev", dev, data["experience"], data["gate"])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            phase_data(
                "dev", data["dev"] + [data["dev"][1]], data["experience"], data["gate"]
            )
        with self.assertRaisesRegex(ValueError, "schedule"):
            phase_data("cold", data["cold"][:-1], data["experience"], data["gate"])

    def test_caches(self):
        kv = deepcopy(self.data["kv"])
        kv[1]["arms"][0]["before"] += 1
        with self.assertRaisesRegex(ValueError, "KV payload"):
            verify_kv(kv)
        extra = deepcopy(self.data["extra"])
        extra[1]["semantic"]["selected"].pop()
        with self.assertRaisesRegex(ValueError, "wrong record"):
            verify_extra(extra, self.data["experience"])

    def test_lesson(self):
        exp = deepcopy(self.data["experience"])
        exp["memory"]["0"]["rules"].clear()
        with self.assertRaisesRegex(ValueError, "incorrect lesson"):
            verify(self.data | {"experience": exp})


if __name__ == "__main__":
    unittest.main()
