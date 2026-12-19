"""A chapter can use one edition of a paper that has two catalog records."""

import unittest

from scripts import research_bibliographies as bibliography


class ChapterReferences(unittest.TestCase):
    url = "https://example.org/paper.pdf#page=2"

    def test_project_draft_has_one_credit_and_a_manuscript_date(self):
        key = "circle_selector"
        chapter = dict(id="routing", file="chapters/routing.qmd", source_ids=[key])
        source = dict(id=key, title="Selector", priority="supplemental", published="2026-12-14")
        paper = dict(lineage_role="project_working_paper", author_credit="Circle Math",
                     status_note="Local teaching draft.")
        link = "[Teaching example](../papers/circle_selector.html)"
        entries, _ = bibliography.chapter_entries(chapter, f"## Decision\n{link}\n{link}",
                                                   {key: source}, {}, {}, {key: paper}, {})
        entry, = entries
        self.assertEqual(entry["author"], [{"literal": "Circle Math"}])
        self.assertEqual(entry["issued"], {"date-parts": [[2026, 12, 14]]})
        self.assertIn("Local teaching draft", entry["note"])
        self.assertIn("author = {{Circle Math}}", bibliography.bibtex(entry))

    def test_edition_is_independent_of_byline(self):
        catalog = "https://example.org/report"
        pdf = "https://example.org/report.pdf"
        source = dict(id="report", title="Report", url=catalog)
        entry = bibliography.inventory_entry(source, {}, "revision")
        self.assertIn(f"Source used: {catalog}.", entry["note"])
        source["edition_url"] = pdf
        entry = bibliography.inventory_entry(source, {}, "revision")
        self.assertEqual(entry["URL"], catalog)
        self.assertIn(f"Source used: {pdf}.", entry["note"])
        self.assertIn("Authorship has not been verified", entry["note"])
        self.assertNotIn("author", entry)
        pinned = "https://example.org/report-v1.pdf"
        meta = {"report": dict(version_used=pinned, metadata_url=catalog, authors=["Research Group"])}
        entry = bibliography.inventory_entry(source, meta, "revision")
        self.assertIn(f"Source used: {pinned}.", entry["note"])
        self.assertEqual(entry["author"], [{"literal": "Research Group"}])

    def render(self, text, *, state="reviewed", review="passage_correction"):
        sources = {key: {"priority": "external_literature"} for key in ("original", "alias")}
        records = {
            key: {"type": "article", "id": key, "title": key, "URL": "https://example.org/" + key, "note": "Catalog."}
            for key in sources
        }
        chapter = {
            "id": "example",
            "file": "chapters/example.qmd",
            "source_ids": ["original"],
            "claim_source_mappings": [{
                "source_id": "original",
                "passage_review_state": state,
                "passage_refs": [self.url],
                "limits": "A < B on these tasks only.",
                review: {"location": "PDF p. 2, Fig. 1"},
            }],
        }
        urls = {bibliography.normalize_url(self.url): "alias"}
        return bibliography.chapter_entries(chapter, text, sources, records, urls, set(), {})

    def test_exact_chapter_reading_takes_precedence_over_catalog_alias(self):
        for review in ("passage_correction", "external_reading"):
            with self.subTest(review=review):
                link = f"[Read]({self.url})"
                rows, html = self.render(f"## Test\n{link}\n{link}", review=review)
                self.assertEqual([row["id"] for row in rows], ["original"])
                note = rows[0]["note"]
                self.assertEqual(note.count("PDF p. 2, Fig. 1"), 1)
                self.assertIn(self.url + " · A < B on these tasks only.", note)
                self.assertIn("paper.pdf" + r"\#page=2", bibliography.bibtex(rows[0]))
                self.assertIn("A &lt; B on these tasks only.", html[0])
                self.assertIn('href="' + self.url + '"', html[0])

    def test_mapping_heading_preserves_only_the_exact_passage(self):
        section = "### Claim-source mapping status\n"
        other = "[Different page](https://example.org/paper.pdf#page=3)"
        rows, _ = self.render(section + other)
        self.assertIn("Assigned background", rows[0]["note"])
        rows, _ = self.render(section + f"[Update rule]({self.url})\n" + other)
        self.assertIn("Cited in passage", rows[0]["note"])
        self.assertIn("Passage reference", rows[0]["note"])
        self.assertIn("PDF p. 2", rows[0]["note"])
        self.assertNotIn("Cited in passage", rows[1]["note"])

    def test_unread_wrong_page_and_example_links_do_not_receive_a_review(self):
        for text, state in (
            (f"[Read]({self.url})", "reviewed_source_note"),
            ("[Read](https://example.org/paper.pdf#page=3)", "reviewed"),
            (f"```markdown\n[Read]({self.url})\n```", "reviewed"),
            ("No link here.", "reviewed"),
        ):
            with self.subTest(text=text, state=state):
                rows, html = self.render(text, state=state)
                self.assertNotIn("PDF p. 2", str(rows))
                self.assertNotIn("PDF p. 2", str(html))
                self.assertIn("Assigned background", rows[0]["note"])

    def test_project_note_needs_its_own_link_and_never_exports_a_private_location(self):
        source = {"plan": {"title": "A proposal", "priority": "supporting", "url": "private://draft"}}
        chapter = {
            "id": "example", "file": "chapters/example.qmd", "source_ids": ["plan"],
            "claim_source_mappings": [{
                "source_id": "plan", "passage_review_state": "reviewed",
                "passage_refs": ["sources/source_notes/plan.md:2-4"],
                "limits": "No evidence for A < B.",
                "author_reading": {"basis": "author_note", "location": "Public note, lines 2–4",
                                   "note_sha256": "a" * 64, "checked_on": "2026-12-11"},
            }],
        }
        local = "../appendices/G_corben_source_corpus.qmd#reading-plan"
        public = bibliography.BOOK + "appendices/G_corben_source_corpus.html#reading-plan"

        def entries(text):
            return bibliography.chapter_entries(chapter, text, source, {}, {}, set(), {})

        link = f"[Proposal]({local})"
        rows, html = entries(f"## Decision\n{link}\n[Again]({public})")
        self.assertIn("Public project note", rows[0]["note"])
        self.assertEqual(rows[0]["note"].count(public), 1)
        self.assertIn("SHA-256 aaaaaaaaaaaa", rows[0]["note"])
        self.assertIn("Public note, lines 2–4", bibliography.bibtex(rows[0]))
        self.assertIn('href="' + public + '"', html[0])
        self.assertIn("A &lt; B", html[0])
        for term in ("private://", "sources/source_notes", ".qmd", "Reported evidence"):
            self.assertNotIn(term, str((rows, html)))
        for other in (link.replace("-plan", "-another"), link.replace("G_corben", "H_corben"),
                      f"```md\n{link}\n```", "`plan`"):
            self.assertNotIn("Public note, lines", str(entries(other)))
        chapter["claim_source_mappings"][0]["passage_review_state"] = "pending"
        self.assertNotIn("Public note, lines", str(entries(link)))

    def test_archived_manuscript_keeps_search_phrases_and_limits_with_the_citation(self):
        source = {"plan": {"title": "A proposal", "priority": "supporting"}}
        review = {"checked_on": "2026-12-11", "paper_sha256": "f" * 64,
                  "passages": [{"lines": "12-14", "find": "Earlier model"}, {"lines": "27-31", "find": "Later model"}]}
        chapter = {"file": "chapters/example.qmd", "source_ids": ["plan"], "claim_source_mappings": [{
            "source_id": "plan", "passage_review_state": "reviewed", "paper_review": review,
            "passage_refs": ["papers/plan.qmd#original-manuscript", "sources/source_notes/plan.md"],
            "limits": "One proposal with two drafts.",
        }]}

        def entries(ref):
            return bibliography.chapter_entries(chapter, f"[Read]({ref})", source, {}, {}, {"plan"}, {})

        ref = "../papers/plan.html#original-manuscript"
        rows, html = entries(ref)
        for value in ("lines 12-14", "lines 27-31", "Earlier model", "Later model", "One proposal with two drafts."):
            self.assertIn(value, rows[0]["note"])
            self.assertIn(value, bibliography.bibtex(rows[0]))
            self.assertIn(value, html[0])
        self.assertIn(bibliography.BOOK + "papers/plan.html#original-manuscript", rows[0]["note"])
        self.assertNotIn("sources/source_notes", str((rows, html)))
        for wrong in ("../papers/plan.html", ref + "-1", ref.replace("plan", "other")):
            self.assertNotIn("Earlier model", str(entries(wrong)))

    def test_another_chapters_full_paper_does_not_upgrade_a_conference_abstract(self):
        abstract = "https://example.org/key-Abstract-Conference.html"
        pdf = "https://example.org/key-Paper-Conference.pdf"
        sources = {"key": {"priority": "external_literature", "url": abstract, "edition_url": pdf}}
        records = {"key": dict(id="key", type="article", title="Report", URL=abstract, note=f"Source used: {pdf}.")}
        mapping = dict(source_id="key", passage_review_state="reviewed", passage_refs=[abstract],
                       limits="Abstract only.", external_reading=dict(basis="abstract", location="Abstract"))
        chapter = dict(file="chapters/case.qmd", source_ids=["key"], claim_source_mappings=[mapping])
        rows, _ = bibliography.chapter_entries(chapter, "", sources, records, {}, set(), {})
        self.assertIn(f"Source used: {abstract}. Abstract only.", rows[0]["note"])
        self.assertNotIn(pdf, rows[0]["note"])
        self.assertEqual(records["key"]["note"], f"Source used: {pdf}.")
        mapping.update(passage_refs=[pdf + "#page=2"], external_reading=dict(basis="paper", location="PDF p. 2"))
        rows, _ = bibliography.chapter_entries(chapter, "", sources, records, {}, set(), {})
        self.assertIn(f"Source used: {pdf}.", rows[0]["note"])
