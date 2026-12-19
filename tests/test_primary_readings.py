"""Primary reading routes and recorded source access are separate fields."""
from copy import deepcopy
import csv
import io
import json
from pathlib import Path
import unittest

from scripts import research_bibliographies as bib

ROOT = Path(__file__).resolve().parents[1]
TRAINING = "governed-model-training-distributed-optimization-and-scaling"


class ReadingRoutes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def load(name):
            return json.loads((ROOT / name).read_bytes())
        cls.chapters = [c for p in load("book_structure.json")["parts"] for c in p["chapters"]]
        cls.records = load("products/worked_source_locators.json")
        cls.sources = {s["id"]: s for s in load("sources/source_inventory.json")}
        cls.papers = {s["source_id"]: s for s in load("papers/paper_library.json")["records"]}

    def test_every_mapping_once_and_training_sources_resolve(self):
        readings = bib.reading_routes(self.records, self.chapters)
        text, counts = bib.mapping_audit(self.chapters, self.sources, self.papers, readings, "a"*40)
        rows = list(csv.DictReader(io.StringIO(text)))
        assigned = {(c["id"], sid) for c in self.chapters for sid in c["source_ids"]}
        self.assertEqual({(r["chapter"], r["source"]) for r in rows}, assigned)
        self.assertEqual(len(rows), len(assigned))
        self.assertEqual(sum(counts[k] for k in ("raw only", "note only", "other or mixed")), len(rows))
        for excluded in ("sources/raw/", "local-project:", "file://", "/Users/"):
            self.assertNotIn(excluded, text)
        training = [row for row in rows if row["chapter"] == TRAINING]
        for row in training:
            external = self.sources[row["source"]]["priority"] == "external_literature"
            self.assertEqual(row["available_route"] == "selected primary reading", external)
            self.assertTrue(row["reading_location"])
            self.assertTrue(row["destination"].startswith("https://"))
        self.assertIn(("the-efficient-asi-hypothesis", "ext_chinchilla_compute_optimal_2022"), readings)

    def test_missing_location_wrong_source_and_stale_mapping(self):
        original = next(row for row in self.records if row.get("reading_only"))
        for change in [dict(locator=" "), dict(source="ext_adam_2015"), dict(mapping_sha256="0"*64)]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                bib.reading_routes([{**original, **change}], self.chapters)
        changed = deepcopy(self.chapters)
        entry = next(c for c in changed if c["id"] == original["chapter"])
        row = next(m for m in entry["claim_source_mappings"] if m["source_id"] == original["source"])
        row["limits"] += " False extension."
        with self.assertRaises(ValueError):
            bib.reading_routes([original], changed)
