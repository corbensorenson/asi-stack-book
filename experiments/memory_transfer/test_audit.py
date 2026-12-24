"""Negative controls for the portable reductions."""

import gzip
import json
import unittest
from audit import PACK, collapse, read, compare


class Evidence(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(gzip.decompress(PACK.read_bytes()))

    def test_decisions(self):
        r = read()["rows"]
        self.assertEqual(
            compare(r, "fusion", "memory")["differences"],
            [[7, 4, 2, 4, -1], [8, 7, 5, 9, 4]],
        )
        self.assertFalse(compare(r, "fusion", "memory")["passes"])
        self.assertFalse(compare(r, "llg", "fusion")["passes"])
        self.assertTrue(compare(r, "fusion", "all")["passes"])

    def test_missing(self):
        self.data["runs"].pop()
        self.assertRaisesRegex(ValueError, "missing run", collapse, self.data)

    def test_code(self):
        self.data["sources"]["core.py"] = "unrelated"
        self.assertRaisesRegex(ValueError, "source drift", collapse, self.data)

    def test_cost(self):
        self.data["runs"][1]["meta"]["profile_flops"] += 1
        self.assertRaisesRegex(ValueError, "work mismatch", collapse, self.data)

    def test_mask(self):
        run = next(r for r in self.data["runs"] if r["meta"]["arm"] == "llg")
        route = run["scores"]["96"]["online"]["three"]
        route[1] = "1" + route[1][1:]
        self.assertRaisesRegex(ValueError, "wrong fixed steps", collapse, self.data)

    def test_changed_route(self):
        run = next(r for r in self.data["runs"] if r["meta"]["arm"] == "fusion")
        route = run["scores"]["96"]["online"]["movement"]
        route[0] = format(int(route[0][0], 16) ^ 1, "x") + route[0][1:]
        self.assertRaisesRegex(ValueError, "routing mismatch", collapse, self.data)

    def test_payload(self):
        self.data["native"]["runs"][2]["trials"][0][0] -= 1
        self.assertRaisesRegex(ValueError, "byte or hardware", collapse, self.data)

    def test_sweep(self):
        self.data["native"]["runs"].reverse()
        self.assertRaisesRegex(ValueError, "sweep order", collapse, self.data)

    def test_pair(self):
        p = self.data["cases"]["96"]
        p["gold"] = p["gold"][1] + p["gold"][1:]
        self.assertRaisesRegex(ValueError, "unpaired", collapse, self.data)
