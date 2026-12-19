"""Claims in single-chapter packets must remain reachable from their chapter."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import book_knowledge_graph as kg
from validate_book_knowledge_graph import check_claim_ownership


class ReferenceReviewTests(unittest.TestCase):
    def setUp(self):
        self.graph = kg.Graph(lambda p: (kg.ROOT / p).read_bytes())
        self.chapters = kg.chapter_records(self.graph)
        self.routes = self.graph.data(kg.REFERENCE_ROUTES)
        self.graph.read = lambda p: (kg.json_bytes(self.routes) if p == kg.REFERENCE_ROUTES
                                     else (kg.ROOT / p).read_bytes())

    def test_competing_decisions_require_review(self):
        self.routes["dependencies"].append(self.routes["dependencies"][0])
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            kg.reviewed_routes(self.graph, self.chapters)

    def test_current_reading_requires_current_source(self):
        first = next(row for row in self.routes["source_topics"] if row["reference"] == "runtime-adapters")
        chapter = self.chapters[first["reading"].split(":")[1]][0]
        chapter["source_ids"].remove(first["sources"][0])
        with self.assertRaisesRegex(ValueError, "does not list"):
            kg.reviewed_routes(self.graph, self.chapters)

    def test_claim_reference_cannot_be_a_chapter_default(self):
        first = next(row for row in self.routes["dependencies"] if "atom" in row)
        del first["atom"]
        with self.assertRaisesRegex(ValueError, "specific starting atom"):
            kg.reviewed_routes(self.graph, self.chapters)

    def test_number_must_match_archived_filename(self):
        self.routes["archive"]["07"]["file"] = self.routes["archive"]["01"]["file"]
        with self.assertRaisesRegex(ValueError, "archive route"):
            kg.reviewed_routes(self.graph, self.chapters)


class GraphCoverage(unittest.TestCase):
    def test_coverage_requires_both_registration_and_a_direct_call(self):
        from validate_validator_coverage import calls_graph_validator

        registry = {"units": [{"script": "validate_product_projections.py",
                               "input_artifacts": ["scripts/validate_book_knowledge_graph.py"]}]}
        header = "import validate_book_knowledge_graph as check\n\ndef main():\n"
        run = header + "    check.main()\n"
        self.assertTrue(calls_graph_validator(registry, run))
        for body in ["pass", "check.helper()", "if False: check.main()", "return\n    check.main()"]:
            with self.subTest(body=body):
                self.assertFalse(calls_graph_validator(registry, header + "    " + body))
        self.assertFalse(calls_graph_validator(registry, run.replace("import validate_", "import other_")))
        self.assertFalse(calls_graph_validator({}, run))
        registry["units"][0]["input_artifacts"] = []
        self.assertFalse(calls_graph_validator(registry, run))

    def test_registered_product_command_propagates_graph_failure(self):
        import validate_book_knowledge_graph as graph
        import validate_product_projections as products
        from validate_validator_coverage import calls_graph_validator

        root = Path(__file__).resolve().parents[1]
        registry = json.loads((root / "validation/registry.json").read_text())
        self.assertTrue(calls_graph_validator(registry, Path(products.__file__).read_text()))
        for args in ([], ["--site", "unused"]):
            with self.subTest(args=args), patch.object(sys, "argv", ["products", *args]):
                with patch.object(graph, "main", side_effect=AssertionError("graph failed")) as check:
                    with self.assertRaisesRegex(AssertionError, "graph failed"):
                        products.main()
                    check.assert_called_once_with()


class ClaimOwnership(unittest.TestCase):
    def graph(self, packet):
        def read(path):
            if path == kg.CHAPTER_HISTORY:
                return b""
            return json.dumps(packet if path == kg.CLAIM_ADDENDA[0] else {"atoms": []}).encode()

        graph = kg.Graph(read)
        graph.node("chapter", "owner", kg.STRUCTURE, "/chapter")
        graph.node("claim", "owner.core", kg.STRUCTURE, "/chapter/core_claim")
        graph.edge("chapter:owner", "owns_claim", "claim:owner.core", kg.STRUCTURE, "/chapter/core_claim")
        kg.claim_records(graph, {"owner": ()})
        return graph

    def test_packet_owner_reaches_new_claim_and_retained_core(self):
        graph = self.graph({"chapter_id": "owner", "atoms": [
            {"id": "owner.core", "claim": "Earlier wording"},
            {"id": "owner.example", "claim": "A separate example", "support_state": "argument"},
        ]})
        claim = graph.nodes["claim:owner.example"]
        self.assertEqual((claim["owner_ref"], claim["state"]), ("owner", "argument"))
        self.assertEqual(len([e for e in graph.edges if e["predicate"] == "owns_claim"]), 2)
        check_claim_ownership({"edges": graph.edges}, graph.nodes, graph.read)

    def test_row_ownership_in_a_collection(self):
        for field in ("chapter_id", "chapter_owner"):
            with self.subTest(field=field):
                graph = self.graph({"atoms": [
                    {"id": "owner.example", "claim": "A separate example", field: "owner"}
                ]})
                check_claim_ownership({"edges": graph.edges}, graph.nodes, graph.read)

    def test_no_guess_from_spelling_or_overriding_a_conflict(self):
        for top, fields in (({}, {}), ({"chapter_id": "other"}, {"chapter_id": "owner"}),
                            ({"chapter_id": "owner"}, {"chapter_owner": "other"}),
                            ({"chapter_id": "owner"}, {"chapter_id": ""})):
            with self.subTest(top=top, fields=fields), self.assertRaisesRegex(ValueError, "/atoms/0"):
                self.graph({**top, "atoms": [{"id": "owner.example", "claim": "Example", **fields}]})

    def test_independent_check_catches_missing_repeated_or_reassigned_edge(self):
        graph = self.graph({"chapter_id": "owner", "atoms": [{"id": "owner.example", "claim": "Example"}]})
        edge = graph.edges[-1]
        self.assertEqual(edge["to"], "claim:owner.example")
        for replacements in ([], [edge, edge], [dict(edge, **{"from": "chapter:other"})]):
            with self.subTest(edges=replacements), self.assertRaises(AssertionError):
                check_claim_ownership({"edges": graph.edges[:-1] + replacements}, graph.nodes, graph.read)


if __name__ == "__main__":
    unittest.main()
