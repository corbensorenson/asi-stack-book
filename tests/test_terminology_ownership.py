"""Regression checks for the glossary's two different ownership conventions."""
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from build_human_reader_current import CONCEPT_ENTRY_POINTS, slugify
from validate_terminology_ownership import GLOSSARY, chapter_titles, validate


class TerminologyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = GLOSSARY.read_text(encoding="utf-8")
        cls.chapters = chapter_titles()

    def reject(self, before, after, message):
        self.assertIn(before, self.source)
        edited = self.source.replace(before, after, 1)
        problems = validate(edited, self.chapters)
        self.assertIn(message, "\n".join(problems), problems)

    def test_both_tables(self):
        self.assertEqual(validate(self.source, self.chapters), [])

    def test_reject_wrong_reader(self):
        self.reject("#concept-lease)", "#concept-qualification)", "Reader link")

    def test_reject_disconnected_anchor(self):
        self.reject("{#term-lease}", "{#term-leases}", "anchor")

    def test_reject_impostor_chapter(self):
        self.reject("[chapter](../chapters/", "[chapter](../chapters/moved-", "owner")

    def test_reject_unknown_chapter(self):
        self.reject("(../chapters/", "(../chapters/moved-", "invalid chapter")

    def test_reject_cross_table_duplicates(self):
        name = self.source.split("| Working definition |", 1)[1].splitlines()[2].split("|")[1].strip()
        self.reject(f"| {name} |", "| lease |", "duplicate")

    def test_escaped_pipe(self):
        edited = self.source.replace("{#term-lease} |", r"{#term-lease} | A \| B. ", 1)
        self.assertNotEqual(edited, self.source)
        self.assertEqual(validate(edited, self.chapters), [])

    def test_reject_bad_row(self):
        self.reject("{#term-lease} |", "{#term-lease} | extra |", "four columns")

    def test_reject_inactive_owner(self):
        before = self.source.split("| Working definition |", 1)[1].splitlines()[2].split("|")[3]
        self.reject(before, " " + chr(96) + "retired" + chr(96) + " [chapter](../chapters/retired.qmd) ", "owner")

    def test_reject_missing_technical_explanation(self):
        row = next(line for line in self.source.splitlines() if "{#term-lease}" in line)
        before = row.split("|")[-2]
        self.reject(before, before.split(";")[-1], "technical explanation")

    def test_reject_repeated_link(self):
        row = next(line for line in self.source.splitlines() if "{#term-lease}" in line)
        first = row.split("|")[-2].split(";")[0].strip()
        self.reject(first, first + "; " + first, "repeats")

    def test_reject_mislabeled_explanation(self):
        row = next(line for line in self.source.splitlines() if "{#term-lease}" in line)
        first = row.split("|")[-2].split(";")[0].strip()
        self.reject(first, "[Outdated chapter]" + first.split("]", 1)[1], "should cite")

    def test_reject_missing_limit(self):
        row = next(line for line in self.source.splitlines() if "{#term-lease}" in line)
        self.reject(row, row.replace(row.split("|")[3], " "), "four columns")

    def test_reject_short_definition(self):
        row = next(line for line in self.source.splitlines() if "{#term-lease}" in line)
        self.reject(row, row.replace(row.split("|")[2], " Maybe. "), "fuller definition")

    def test_reject_missing_primary(self):
        row = next(line for line in self.source.splitlines() if "{#term-lease}" in line)
        self.reject(row, "", "missing Reader term lease")

    def test_lineage_and_provisional_status(self):
        self.reject("normative architecture definition", "initial definition", "provisional")
        self.reject("normative architecture definition", "lineage label", "explain its lineage")

    def test_explanation_owners(self):
        expected = {key: {owner} for term, _, owner, _, key in CONCEPT_ENTRY_POINTS
                    if slugify(term) == key}
        # The Reader illustrates these decisions with different or narrower examples.
        expected["lease"] = {"system-boundaries-and-authority", "resource-economics-and-token-budgets",
                             "privacy-data-rights-and-information-flow-governance"}
        expected["qualification"] = {"readiness-gates-residual-escrow-and-quarantine"}
        expected["observation"].add("artifact-graphs-audit-logs-and-replay")
        for slug, owners in expected.items():
            with self.subTest(term=slug):
                row = next(line for line in self.source.splitlines() if "{#term-" + slug + "}" in line)
                links = re.findall(r"\.\./chapters/([a-z0-9-]+)\.qmd", row)
                self.assertCountEqual(links, owners)

    def test_preserve_reference_coverage(self):
        self.assertGreaterEqual(self.source.count("[chapter](../chapters/"), 51)


if __name__ == "__main__":
    unittest.main()
