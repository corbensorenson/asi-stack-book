from datetime import date
from pathlib import Path
import sys
import unittest
import tempfile
from unittest.mock import patch
from datetime import datetime, timezone


sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from chapter_freshness import declarations, rendered_errors, UNRECORDED_REVIEW
import sync_scaffold
from projection_files import ProjectionFiles

TODAY=date(2026,10,3)
def source(fields):
    return '---\n'+fields+'\n---\n\n## Chapter status\n\n| Field | Value |\n|---|---|\n| Last updated | 1999-12-31 |\n'
def html(rows):
    return '<section id="chapter-status"><h2>Chapter status</h2><table>'+''.join('<tr><td>'+k+'</td><td>'+v+'</td></tr>' for k,v in rows)+'</table></section>'

class ChapterFreshnessTests(unittest.TestCase):
    def test_status_has_one_date_owner(self):
        from chapter_freshness import duplicate_dates
        stale = source('last_updated: "2026-07-16"')
        self.assertTrue(duplicate_dates(stale))
        self.assertTrue(duplicate_dates(stale.replace('Last updated', 'Chapter revision')))
        current = stale.replace('Last updated | 1999-12-31',
                                'Chapter revision | See `last_updated` in the front matter')
        self.assertFalse(duplicate_dates(current))
        self.assertEqual(declarations(current, as_of=TODAY), declarations(stale, as_of=TODAY))
        self.assertNotIn('source_reviewed_on', declarations(current, as_of=TODAY))

    def test_coverage_route_must_be_visible_in_the_correct_chapter_row(self):
        expected = {"last_updated": "2026-10-03"}
        route = ('<a href="../appendices/A_source_matrix.html#coverage-abc">'
                 'Check assignments, mappings and open reviews</a>')
        good = html([("Chapter revision", expected["last_updated"]),
                     ("Source review", UNRECORDED_REVIEW), ("Source coverage", route)])
        self.assertEqual([], rendered_errors(good, expected, chapter_id="abc"))
        for broken in (good.replace("#coverage-abc", "#coverage-other"),
                       good.replace("<a ", "<a hidden "), good.replace(route, route * 2),
                       good.replace("Source coverage", "Other")):
            self.assertTrue(rendered_errors(route + broken, expected, chapter_id="abc"))

    def test_current_coverage_does_not_inherit_historical_counts(self):
        from validate_book import coverage_errors

        chapter = {"source_ids": ["a", "b"], "claim_source_mappings": [
            {"source_id": "a", "passage_review_state": "reviewed", "passage_refs": ["page 2"]}]}
        for text in ("Appendix C maps all assigned source notes.", "All assignments have reviewed mappings.",
                     "All twenty-three assigned sources have bounded mappings.",
                     "| Primary source records | 4 assignments. |", "| Source mapping review | 2/2 assigned sources |",
                     "The mappings cover the assigned sources."):
            with self.subTest(text=text):
                self.assertTrue(coverage_errors(chapter, text))
        for text in ("The original nine assigned source notes have mappings.",
                     "No decision turns on any one assigned source.",
                     "This is not a fresh review of all assigned sources.",
                     "| Source mapping review | 1/2 assigned sources |"):
            self.assertEqual([], coverage_errors(chapter, text))
        chapter["claim_source_mappings"].append({"source_id": "b", "passage_review_state": "reviewed"})
        text = "All two assigned sources have passage-reviewed mappings."
        self.assertTrue(coverage_errors(chapter, text))
        chapter["claim_source_mappings"][1]["passage_refs"] = ["page 4"]
        self.assertEqual([], coverage_errors(chapter, text))

    def test_visual_note_round_trip_preserves_all_openings_and_body_whitespace(self):
        import sync_visual_edition_embeds as embeds
        from visual_chapter_source import canonicalize_chapter_source
        root = Path(__file__).resolve().parents[1]
        packet = {"chapter_id": "example", "lifecycle_state": "stale"}
        block = embeds.BEGIN.format(**packet) + "\nGenerated\n" + embeds.END.format(**packet)
        chapters = sorted((root / "chapters").glob("*.qmd"))
        self.assertTrue(chapters)
        for path in chapters:
            with self.subTest(chapter=path.name):
                original = canonicalize_chapter_source(path.read_text()) + "\n\n\nEnd.\n"
                projected = embeds.insert_after_front_matter(original, block)
                self.assertEqual(canonicalize_chapter_source(projected), original)
                self.assertEqual(embeds.reconcile(projected, packet)[0], original)

    def test_new_scaffold_dates_creation_in_utc_and_has_one_date_owner(self):
        chapter={'id':'new-owner','title':'New owner','file':'chapters/new-owner.qmd','_part_id':'part','_part_title':'Part'}
        with tempfile.TemporaryDirectory() as directory, patch.object(sync_scaffold,'ROOT',Path(directory).resolve()), patch.object(sync_scaffold,'datetime') as clock:
            clock.now.return_value=datetime(2026,10,3,0,1,tzinfo=timezone.utc)
            files=ProjectionFiles(write=False)
            self.assertTrue(sync_scaffold.write_chapter_stub(chapter,[],files=files))
            body=files.text(Path(directory).resolve()/chapter['file'])
            self.assertEqual({'last_updated':'2026-10-03','draft_maturity':'generated starting point'},declarations(body,as_of=TODAY))
            clock.now.assert_called_once_with(timezone.utc)
            self.assertNotIn('| Last updated |',body)
            self.assertFalse((Path(directory).resolve()/chapter['file']).exists())
            self.assertFalse(sync_scaffold.write_chapter_stub(chapter,[],files=files))
            self.assertEqual(body,files.text(Path(directory).resolve()/chapter['file']))
    def test_existing_scaffold_sync_and_explicit_rewrite_preserve_declared_events(self):
        chapter={'id':'existing-owner','title':'Existing owner','file':'chapters/existing-owner.qmd','_part_id':'part','_part_title':'Part'}
        fields='last_updated: "2026-07-16"\ndraft_maturity: "v0.3 manuscript draft"\nsource_reviewed_on: "2026-08-09"\nsource_review_scope: "Only two assigned passages"'
        with tempfile.TemporaryDirectory() as directory, patch.object(sync_scaffold,'ROOT',Path(directory).resolve()), patch.object(sync_scaffold,'datetime') as clock:
            path=Path(directory).resolve()/chapter['file'];path.parent.mkdir();path.write_text(source(fields));before=path.read_bytes();stamp=path.stat().st_mtime_ns
            files=ProjectionFiles(write=False)
            self.assertFalse(sync_scaffold.write_chapter_stub(chapter,[],files=files))
            self.assertTrue(sync_scaffold.write_chapter_stub(chapter,[],rewrite=True,files=files))
            self.assertEqual(declarations(before.decode(),as_of=TODAY),declarations(files.text(path),as_of=TODAY))
            clock.now.assert_not_called()
            self.assertEqual(before,path.read_bytes());self.assertEqual(stamp,path.stat().st_mtime_ns)
    def test_revision_and_scoped_source_review_are_distinct_events(self):
        fields='last_updated: "2026-07-16"\nsource_reviewed_on: "2026-08-09"\nsource_review_scope: "Reviewed the two assigned mechanism passages"'
        value=declarations(source(fields),as_of=TODAY)
        self.assertEqual({'last_updated':'2026-07-16','source_reviewed_on':'2026-08-09','source_review_scope':'Reviewed the two assigned mechanism passages'},value)
        changed=declarations(source(fields.replace('2026-07-16','2026-09-01')),as_of=TODAY)
        self.assertEqual(value['source_reviewed_on'],changed['source_reviewed_on'])
        self.assertEqual('2026-09-01',changed['last_updated'])
    def test_invalid_dates_and_future_events_refuse(self):
        for raw in ('true','20261002','"2026-W40-5"','"2026-02-30"','"2027-01-01"','2026-10-02T12:00:00Z'):
            with self.subTest(raw=raw),self.assertRaises(ValueError):declarations(source('last_updated: '+raw),as_of=TODAY)
        self.assertEqual('2026-02-28',declarations(source('last_updated: 2026-02-28'),as_of=TODAY)['last_updated'])
    def test_duplicate_dates_and_unscoped_review_refuse(self):
        for fields in ('last_updated: "2026-07-16"\nlast_updated: "2026-08-09"',
                       'last_updated: "2026-07-16"\nsource_reviewed_on: "2026-08-09"',
                       'last_updated: "2026-07-16"\nsource_review_scope: "Review scope without an event"',
                       'last_updated: "2026-07-16"\nsource_reviewed_on: "2026-08-09"\nsource_review_scope: " "'):
            with self.subTest(fields=fields),self.assertRaises(ValueError):declarations(source(fields),as_of=TODAY)
    def test_maturity_is_one_visible_declaration(self):
        fields = 'last_updated: "2026-07-16"\ndraft_maturity: "v0.3 manuscript draft"'
        expected = declarations(source(fields), as_of=TODAY)
        rows = [('Chapter revision', '2026-07-16'), ('Source review', UNRECORDED_REVIEW)]
        maturity = ('Manuscript maturity', 'v0.3 manuscript draft')
        good = html(rows + [maturity])
        self.assertEqual([], rendered_errors(good, expected))
        for bad in (html(rows), html(rows + [maturity, maturity]), good.replace('v0.3', 'v0.2')):
            self.assertTrue(rendered_errors(bad, expected))
        self.assertTrue(rendered_errors(good, {'last_updated': '2026-07-16'}))
        with self.assertRaises(ValueError):
            declarations(source(fields.replace('v0.3 manuscript draft', ' ')), as_of=TODAY)

    def test_date_display_must_match_actual_declared_owner(self):
        expected={'last_updated':'2026-07-16'}
        rows=[('Chapter revision','2026-07-16'),('Source review',UNRECORDED_REVIEW)]
        self.assertEqual([],rendered_errors(html(rows),expected))
        self.assertTrue(rendered_errors(html([('Chapter revision','2026-08-09'),rows[1]]),expected))
        self.assertTrue(rendered_errors(html(rows+[rows[0]]),expected))
        self.assertTrue(rendered_errors(html(rows+[('Last updated','1999-12-31')]),expected))
    def test_source_review_date_and_scope_cannot_be_laundered_by_revision(self):
        expected={'last_updated':'2026-07-16','source_reviewed_on':'2026-08-09','source_review_scope':'Only the assigned mechanism passages'}
        rows=[('Chapter revision','2026-07-16'),('Source review','2026-08-09'),('Source review scope',expected['source_review_scope'])]
        self.assertEqual([],rendered_errors(html(rows),expected))
        for bad in ([rows[0],('Source review','2026-07-16'),rows[2]],rows[:2],rows+[rows[2]]):
            self.assertTrue(rendered_errors(html(bad),expected))
    def test_hidden_or_outside_status_dates_do_not_satisfy_display_contract(self):
        rows=[('Chapter revision','2026-07-16'),('Source review',UNRECORDED_REVIEW)]
        good=html(rows);expected={'last_updated':'2026-07-16'}
        for bad in (good.replace('<table>','<table hidden>'),good.replace('id="chapter-status"','id="unrelated"'),good.replace('2026-07-16','<span hidden>2026-07-16</span>')):
            with self.subTest(bad=bad):self.assertTrue(rendered_errors(bad,expected))

if __name__=='__main__':unittest.main()
