"""A source's role, document form and original description stay distinct."""
import json
from pathlib import Path
import unittest

from scripts import research_bibliographies as bib
from scripts import research_dictionary as dictionary


class SourceIndexTests(unittest.TestCase):
    def test_inventory_vocabulary_is_deliberate(self):
        root = Path(__file__).resolve().parents[1]
        rows = json.loads((root / "sources/source_inventory.json").read_bytes())
        labels = [label for group in bib.FORM_GROUPS.values() for label in group.split()]
        self.assertEqual(len(labels), len(set(labels)))
        self.assertFalse({r.get("source_type") for r in rows if r.get("source_type")} - set(labels))
        facets = bib.source_index_facets(lambda name: (root / name).read_bytes())
        self.assertEqual(len(rows), len(facets))
        for row in rows:
            self.assertEqual(row.get("source_type"), facets["source:" + row["id"]]["source_type"])

    def test_similar_words_do_not_equate_a_notice_with_a_standard(self):
        self.assertNotEqual(bib.SOURCE_FORMS["official_standards_announcement"], bib.SOURCE_FORMS["standard"])
        self.assertNotEqual(bib.SOURCE_FORMS["provider_policy"], bib.SOURCE_FORMS["official_docs"])
        self.assertNotEqual(bib.SOURCE_FORMS["preprint"], bib.SOURCE_FORMS["peer_reviewed_research_article"])

    def test_unknown_type_is_not_inferred_from_a_url_or_title(self):
        for kind in (None, "emerging_kind"):
            row = {"priority": "external_literature", "url": "https://example.org/preprint",
                   "title": "Government standard", "source_type": kind}
            fields = bib.source_facets(row, None, {})
            self.assertEqual("Other or unspecified", fields["form"])
            self.assertEqual(kind, fields["source_type"])
            self.assertIsNone(fields["bibliography_venue"])

    def test_edition_descriptions_survive_together(self):
        row = {"priority": "external_literature", "venue": "Journal <B>", "source_type": "arxiv"}
        fields = bib.source_facets(row, None, {"venue": "Archive A"})
        result = dictionary.source_description(fields)
        self.assertIn("Inventory venue — Journal &lt;B&gt;", result)
        self.assertIn("Bibliography venue — Archive A", result)
        self.assertNotIn("<B>", result)

    def test_book_role_is_orthogonal_to_document_form(self):
        row = {"priority": "must_use", "source_type": "technical_whitepaper"}
        paper = {"source_id": "example", "document_class": "technical_whitepaper"}
        original = bib.source_facets(row, paper, {})
        derived = bib.source_facets(row, dict(paper, lineage_role="derived_book_synthesis"), {})
        self.assertEqual(original["form"], derived["form"])
        self.assertNotEqual(original["role"], derived["role"])
        self.assertEqual(original["priority"], derived["priority"])

    def test_missing_coverage_fails_instead_of_silently_omitting_a_source(self):
        source = {"kind": "source", "title": "A", "id": "source:a"}
        with self.assertRaisesRegex(ValueError, "inventory"):
            dictionary.works_index({"edges": []}, {"source:a": source}, {})


class SourceRelationshipTests(unittest.TestCase):
    def test_same_edition_keeps_both_ids_and_both_locators(self):
        records = {
            "one": {"priority": "external_literature", "arxiv_id": "2000.12345v1"},
            "two": {"priority": "external_literature", "arxiv_id": "2000.12345v2"},
        }
        metadata = {"one": {"authors": ["Reader, Kim"], "version_used": "https://example.org/v1"},
                    "two": {"authors": ["Kim Reader"], "version_used": "https://example.org/v2"}}
        matches = bib.source_matches(records, metadata)
        self.assertEqual(matches["one"]["two"], {"identifier": 1, "byline": 1})
        metadata["two"]["version_used"] = "https://example.org/v1"
        peers = bib.source_relationships(records, metadata, {})
        self.assertEqual(peers["one"][0]["id"], "source:two")
        self.assertEqual(peers["two"][0]["id"], "source:one")
        self.assertEqual(peers["one"][0]["edition_route"], 1)
        self.assertNotEqual(records["one"]["arxiv_id"], records["two"]["arxiv_id"])

    def test_title_is_insufficient_and_overlaps_do_not_chain(self):
        rows = {k: {"priority": "external_literature", "title": "Same title"} for k in "abc"}
        rows["a"]["doi"] = "https://doi.org/10.1212/A"
        rows["b"]["doi"] = "10.1212/a"
        matches = bib.source_matches(rows, {"b": {"authors": ["K. Jones"]}, "c": {"authors": ["K. Jones"]}})
        self.assertEqual(matches["a"], {"b": {"identifier": 1}})
        self.assertEqual(matches["c"], {"b": {"byline": 1}})

    def test_one_catalog_address_cannot_establish_edition_identity(self):
        rows = {k: {"priority": "external_literature", "url": "https://example.org/policy"} for k in "xy"}
        metadata = {k: {"version_used": "https://example.org/" + k} for k in rows}
        self.assertEqual(bib.source_matches(rows, metadata)["x"]["y"], {"catalog_route": 1})

    def test_canonical_links_are_symmetric_and_every_declared_variant_has_a_peer(self):
        root = Path(__file__).resolve().parents[1]
        facets = bib.source_index_facets(lambda name: (root / name).read_bytes())
        for key, row in facets.items():
            if row["priority"] == "must_use_variant":
                self.assertTrue(any("author_lineage" in x for x in row["relationships"]), key)
            for peer in row["relationships"]:
                self.assertNotEqual(key, peer["id"])
                self.assertIn(dict(peer, id=key), facets[peer["id"]]["relationships"])
        for first, second, _ in bib.AUTHOR_RELATIONS:
            self.assertIn("source:" + first, facets)
            self.assertIn("source:" + second, facets)
