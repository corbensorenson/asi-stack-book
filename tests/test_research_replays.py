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
