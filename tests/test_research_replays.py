import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import research_studies as studies
from research_case_rows import rows_for


class ReplayStudies(unittest.TestCase):
    def test_preserve_grouping_and_failed_comparisons(self):
        records = json.loads((ROOT / studies.RECORDS).read_bytes())
        runs = {row["format"]: row for row in records["runs"]}
        for kind, rows, name, value in (
            ("precision_recheck", 69, "gain", 1148),
            ("cache_placement", 4, "passed", 0),
            ("review_decisions", 4, "minimum", 18),
            ("compression_decisions", 4, "cleared", 0),
        ):
            with self.subTest(kind=kind):
                data = json.loads((ROOT / runs[kind]["result"]).read_bytes())
                self.assertEqual(rows, len(rows_for(kind, data)))
                self.assertEqual(value, studies.metrics(kind, data)[name])
                if kind == "precision_recheck":
                    data["pooled"]["gap"]["switched"] += 1
                elif kind == "cache_placement":
                    data["cells"].popitem()
                elif kind == "review_decisions":
                    data["test"]["q4"]["n"] += 1
                else:
                    data["transfer"]["q4"]["full"]["count"] -= 1
                with self.assertRaises(ValueError):
                    studies.metrics(kind, data)

    def test_decisions_do_not_float_to_a_different_result(self):
        manifest = json.loads((ROOT / studies.RECORDS).read_bytes())
        questions = studies.studies_from(manifest, lambda path: (ROOT / path).read_bytes())
        self.assertEqual({s["id"] for s in questions}, set(studies.DECISIONS) | set(studies.PRICES))
        for s in questions:
            row = s["decision"]
            run, = [r for r in s["runs"] if r["id"] == row["run"]]
            self.assertEqual(row["result_sha256"], run["result_sha256"])
            self.assertEqual(row["locator"], f"study-{s['id']}.html#run-{run['id']}")
            for key in ("scope", "reconsider", "unpriced", "advice", "observation"):
                self.assertTrue(row[key])
        for surface in (studies.HOME_EXCERPT, studies.READER_EXCERPT):
            excerpt = (ROOT / surface).read_text()
            for study in questions:
                if study["id"] in studies.DECISIONS:
                    for field in ("locator", "advice", "observation"):
                        self.assertIn(study["decision"][field], excerpt)
        runs = {r["id"]:r for s in questions for r in s["runs"]}
        more = runs["receiver-availability"]["metrics"]
        for change in ({"pairs":289}, {"matched_bytes":None},
                       {"matched_calls":480, "additional_calls":288}):
            original = more.copy()
            more.update(change)
            with self.assertRaises(ValueError):
                studies.short_table(questions,".")
            more.update(original)
        runs["consumer-delivery"]["metrics"]["target"][2] += 1
        with self.assertRaises(ValueError):
            studies.short_table(questions,".")

