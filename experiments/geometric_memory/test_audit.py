import copy
import gzip
import json
import unittest

from audit import PACK, audit, decision, grade, summarize


class Archive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(gzip.decompress(PACK.read_bytes()))

    def test_mutations(self):
        for defect in (
            "missing",
            "label",
            "truncated",
            "budget",
            "training",
            "duplicate",
            "leak",
            "origin",
        ):
            with self.subTest(defect=defect):
                d = copy.deepcopy(self.data)
                row = next(r for r in d["runs"] if r["arm"] == "window")
                if defect == "missing":
                    d["runs"].pop()
                elif defect == "label":
                    d["gold"]["preserve128"] = d["gold"]["overwrite128"]
                elif defect == "truncated":
                    row["scores"]["recall32"] = row["scores"]["recall32"][:-1]
                elif defect == "budget":
                    next(r for r in d["runs"] if r["arm"] == "spin")["scores"][
                        "adaptive"
                    ]["random"] = "0" * 512
                elif defect == "training":
                    row["train_hash"] = "0" * 64
                elif defect == "duplicate":
                    d["runs"][1] = d["runs"][0]
                elif defect == "leak":
                    row["scores"]["overwrite128"] = d["gold"]["overwrite128"]
                else:
                    row["code"]["models.py"] = "0" * 64
                with self.assertRaises(ValueError):
                    audit(d)

    def test_last_write_cheat(self):
        s = copy.deepcopy(
            next(r for r in self.data["runs"] if r["arm"] == "delta")["scores"]
        )
        s["overwrite128"] = s["preserve128"] = self.data["gold"]["overwrite128"]
        r = grade(self.data["gold"], s)
        self.assertEqual(
            (r["overwrite128"], r["preserve128"], r["both128"]), (512, 0, 0)
        )

    def test_neighbor(self):
        from neighbor import counts

        rows = list(counts(self.data, "vector"))
        self.assertEqual([r["eligible"] for r in rows], [388] * 3)
        self.assertEqual([r["neighbor"] for r in rows], [387, 388, 388])
        self.assertEqual(sum(r["correct_with_neighbor"] for r in rows), 0)
        self.assertEqual(sum(r["correct_without_neighbor"] for r in rows), 36)

    def test_outcomes(self):
        rows = audit(self.data)
        self.assertEqual(
            decision(rows),
            {"paired_counts": [-316, 165, 0], "mean_pp": -9.8307, "gate": False},
        )
        self.assertEqual(summarize(rows), (PACK.parent / "scores.json").read_text())
        self.assertEqual(sum(r["both128"] for r in rows["vector"]), 1536)
        self.assertEqual(sum(r["reverse128"] for r in rows["vector"]), 36)
        edited = copy.deepcopy(rows)
        edited["delta"][0]["both128"] += 1
        self.assertNotEqual(summarize(rows), summarize(edited))
