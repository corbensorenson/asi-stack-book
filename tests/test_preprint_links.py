"""A publisher link and an arXiv identifier can describe different editions."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from sync_scaffold import external_source_links
from validate_source_appendices import preprint_link_errors


class PreprintLinks(unittest.TestCase):
    def setUp(self):
        self.record = {
            "id": "ext_example",
            "priority": "external_literature",
            "arxiv_id": "1234.56789",
            "url": "https://example.org/article",
        }

    @staticmethod
    def row(key, links):
        return f"| `{key}` | Article | {links} |"

    def test_retains_both_destinations(self):
        links = external_source_links(self.record)
        self.assertIn("[source](https://example.org/article)", links)
        self.assertIn("[arXiv:1234.56789](https://arxiv.org/abs/1234.56789)", links)
        self.assertFalse(preprint_link_errors([self.record], self.row("ext_example", links)))

    def test_no_preprint_and_versioned_older_identifier(self):
        catalog = dict(self.record, arxiv_id=None)
        self.assertEqual(external_source_links(catalog), "[source](https://example.org/article)")
        version = dict(self.record, arxiv_id="math/0406077",
                       url="https://arxiv.org/pdf/math/0406077v1")
        links = external_source_links(version)
        self.assertEqual(links, "[arXiv:math/0406077](https://arxiv.org/pdf/math/0406077v1)")
        self.assertFalse(preprint_link_errors([version], self.row("ext_example", links)))
        changed = links.replace("v1)", "v2)")
        self.assertTrue(preprint_link_errors([version], self.row("ext_example", changed)))

    def test_wrong_label_destination_or_lost_original(self):
        original = "[source](https://example.org/article)"
        correct = "[arXiv:1234.56789](https://arxiv.org/abs/1234.56789)"
        for links in (
            "[arXiv:1234.56789](https://example.org/article)",
            original + correct.replace("1234.56789]", "1234.56788]"),
            original + correct.replace("1234.56789)", "1234.56788)"),
            original + correct.replace("arxiv.org", "example.org"),
            original + correct + correct,
            original,
            correct,
        ):
            with self.subTest(links=links):
                self.assertTrue(preprint_link_errors([self.record], self.row("ext_example", links)))

    def test_same_paper_cannot_cover_another_entry(self):
        other = dict(self.record, id="ext_second")
        links = external_source_links(self.record)
        row = self.row("ext_example", links)
        second = self.row("ext_second", links)
        self.assertFalse(preprint_link_errors([self.record, other], row + "\n" + second))
        for changed in (row, row + "\n" + row, row + "\n" + second + "\n" + second):
            self.assertTrue(preprint_link_errors([self.record, other], changed))
