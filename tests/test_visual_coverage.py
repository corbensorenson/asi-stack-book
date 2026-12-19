"""Coverage depends on graph content rather than Mermaid source wrapping."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_visual_coverage import diagram_errors, diagram_stats, is_substantive_diagram


class VisualCoverageTests(unittest.TestCase):
    def test_plain_code_cannot_pass_as_a_second_diagram(self):
        graph = (
            '```{mermaid}\n%%| fig-cap: "Proposed sequence."\nflowchart LR\n'
            '  accTitle: Task review\n  accDescr: A checks work from B.\nB --> A\n```\n'
        )
        self.assertEqual([], diagram_errors(graph))
        errors = diagram_errors(graph + graph.replace("{mermaid}", "mermaid"))
        self.assertEqual(len(errors), 1)
        self.assertIn("Diagram 2", errors[0])

    def test_caption_does_not_replace_the_accessible_description(self):
        graph = (
            '```{mermaid}\n%%| fig-cap: "Illustrative evidence flow."\nflowchart TD\n'
            '  accTitle: Two reviews\n  accDescr: Both reviews use one input.\nA --> B\n```'
        )
        self.assertFalse(diagram_errors(graph))
        for value in ("", "Two reviews", "Illustrative evidence flow."):
            with self.subTest(value=value):
                self.assertTrue(diagram_errors(graph.replace("Both reviews use one input.", value)))
        self.assertTrue(diagram_errors(graph.replace("accTitle:", "label:")))

    def test_metadata_must_be_present_once_on_each_chart(self):
        graph = (
            '```{mermaid}\n%%| fig-cap: "Proposed evidence flow."\nflowchart TD\n'
            '  accTitle: A shared input\n  accDescr: Two reports copy the same file.\n'
            '  File --> Report1\n  File --> Report2\n```\n'
        )
        self.assertFalse(diagram_errors(graph * 2))
        lines = graph.splitlines(keepends=True)
        for i in (1, 3, 4):
            for copies in (0, 2):
                with self.subTest(line=i, copies=copies):
                    altered = "".join(lines[:i] + [lines[i]] * copies + lines[i + 1:])
                    errors = diagram_errors(graph + altered)
                    self.assertTrue(errors)
                    self.assertTrue(all("Diagram 2" in message for message in errors))

    def test_late_caption_cannot_pass_as_a_quarto_option(self):
        graph = (
            '```{mermaid}\nflowchart TD\n%%| fig-cap: "Proposed evidence flow."\n'
            '  accTitle: A shared input\n  accDescr: Two reports copy one file.\n'
            '  File --> Report1\n  File --> Report2\n```'
        )
        self.assertTrue(diagram_errors(graph))

    def test_alt_text_cannot_inflate_graph_coverage(self):
        text = 'flowchart LR\naccTitle: A["one"] --> B["two"]\naccDescr: A -- yes --> B'
        self.assertEqual((0, 0, 0), diagram_stats(text)[1:])

    def test_compact_and_expanded_graphs_have_same_coverage(self):
        nodes = 'A["Observe"]; B["Forecast"]; C{"Admit?"}; D["Plan"]; E["Attempt"]; F["Residual"]; G["Review"]'
        edges = 'A --> B --> C; C -- eligible --> D --> E --> F; C -- refuse --> G; F -- material --> G; G --> A'
        compact = "flowchart TD\n" + nodes + "\n" + edges
        expanded = compact.replace("; ", "\n")
        self.assertEqual(diagram_stats(compact)[1:], diagram_stats(expanded)[1:])
        self.assertEqual((8, 7, 3), diagram_stats(compact)[1:])
        self.assertTrue(is_substantive_diagram(compact))
        self.assertTrue(is_substantive_diagram(expanded))

    def test_unlabeled_chains_do_not_count_as_labels(self):
        self.assertEqual(0, diagram_stats('flowchart TD\nA --> B --> C\nB -.-> D')[3])
        self.assertFalse(is_substantive_diagram('flowchart TD\nA["A"] --> B["B"]'))

    def test_existing_label_syntaxes_remain_supported(self):
        for edge in ('A -- "review" --> B', 'A -->|review| B', 'A --|review|--> B', 'A->>B: review'):
            with self.subTest(edge=edge):
                self.assertEqual(1, diagram_stats(edge)[3])


if __name__ == "__main__":
    unittest.main()
