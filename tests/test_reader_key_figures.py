"""Historical and current illustrations retain distinct review obligations."""

from contextlib import redirect_stderr, redirect_stdout
import io
import re
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import validate_reader_key_figures as figures
import validate_reader_key_figure_contrast as contrast
import validate_reader_key_figure_geometry as geometry
import validate_reader_visual_identity as identity


class FigurePlacement(unittest.TestCase):
    def setUp(self):
        rows = figures.load_json(figures.MANIFEST)["reader_handoff_contract"]["key_figure_targets"]
        self.current = {Path(row["draft_asset_path"]).name: row for row in rows}

    def test_explicit_id_overrides_inferred_heading(self):
        text = "## Different words {#earlier-link}"
        self.assertTrue(figures.has_heading(text, "earlier-link"))
        self.assertFalse(figures.has_heading(text, "different-words"))
        self.assertFalse(figures.has_heading(text + "\n" + text, "earlier-link"))
        self.assertFalse(figures.has_heading("a footnote {#earlier-link}", "earlier-link"))
        self.assertTrue(figures.has_heading("## Different words", "different-words"))

    def test_no_substitute_for_unavailable_history(self):
        with patch.object(figures, "historical_bytes", side_effect=ValueError("missing revision")):
            with self.assertRaisesRegex(ValueError, "missing revision"):
                figures.main()

    def test_draft_placement_still_requires_its_own_review_boundary(self):
        key = "evidence-state-ladder.svg"
        row = self.current[key]
        chapter = row["text_equivalent_ref"].split("#")[0]
        original = figures.historical_bytes(figures.REFERENCE, chapter).decode()
        errors = []
        figures.validate_live_surface(row, "saved", key, errors, original=original)
        self.assertEqual(errors, [])
        figures.validate_live_surface(row, "saved", key, errors,
                                      original=re.sub("draft reader aid", "approved", original, flags=re.I))
        self.assertTrue(any("draft reader aid" in issue for issue in errors))

    def test_changed_reference_record_stops_review(self):
        read = Path.read_bytes

        def modified(p):
            return read(p) + (b" " if p == figures.MANIFEST else b"")

        output = io.StringIO()
        with patch.object(Path, "read_bytes", modified), redirect_stdout(output), self.assertRaises(SystemExit):
            figures.main()
        self.assertIn("manifest differs", output.getvalue())

    def test_revised_chapters_must_keep_anchor_alt_and_limit(self):
        for key, phrase in [("evidence-state-ladder.svg", "Stronger wording alone leaves support unchanged."),
                            ("intent-to-artifact-trace.svg", "does not authorize dispatch")]:
            row = self.current[key]
            chapter, anchor = row["text_equivalent_ref"].split("#")
            text = (figures.ROOT / chapter).read_text()
            for part in [phrase, anchor, "fig-alt=", "![Proposed "]:
                with self.subTest(key=key, missing=part):
                    self.assertIn(part, text)
                    errors = []
                    with patch.object(Path, "read_text", return_value=text.replace(part, "")):
                        figures.validate_live_surface(row, "current", key, errors)
                    self.assertTrue(errors)

    def test_visible_scope_and_historical_labels_are_separate(self):
        for key, limits in figures.REVISED.items():
            path = figures.ROOT / self.current[key]["draft_asset_path"]
            data = path.read_bytes()
            errors = []
            figures.validate_svg(path, "new", errors)
            self.assertEqual(errors, [])
            figures.validate_svg(path, "historical", errors, original=data)
            self.assertTrue(any("draft" in e for e in errors))
            for limit in limits:
                with self.subTest(key=key, missing=limit), patch.object(
                        Path, "read_bytes", return_value=re.sub(limit.encode(), b"", data, flags=re.I)):
                    errors = []
                    figures.validate_svg(path, "new", errors)
                    self.assertTrue(any("visible proposal" in e for e in errors))


class FigureReplay(unittest.TestCase):
    """A clean historical replay must not conceal damage to the working copy."""

    def setUp(self):
        self.path = figures.ROOT / figures.PORTRAIT
        self.live = self.path.read_bytes()
        self.saved = figures.historical_bytes(figures.REFERENCE, figures.PORTRAIT)
        self.assertNotEqual(self.live, self.saved)

    def test_live_failures_survive_historical_success(self):
        for module, before, after, reason in [
            (geometry, b"M280 218 V246", b"M280 218 V258", "broken connector"),
            (geometry, b'y="777"', b'y="809"', "overlapping baselines"),
            (geometry, b'x="52" y="143"', b'x="2" y="143"', "invalid label"),
            (geometry, b'width="496"', b'width="556"', "bounds"),
            (contrast, b"#18202a", b"#f7f9fb", "text contrast"),
            (contrast, b"font-size: 20px", b"font-size: 11px", "small or unknown"),
            (contrast, b'fill="#256b7c"', b'fill="#f7f9fb"', "panel contrast"),
            (contrast, b"url(#arrow)", b"url(#missing)", "arrowhead"),
            (identity, b"Proposed responsibilities", b"Deployed", "visible proposal"),
            (identity, b"560 1190", b"1200 760", "portrait layout"),
        ]:
            self.assertIn(before, self.live)
            changed = self.live.replace(before, after, 1)
            original = Path.read_bytes
            with self.subTest(module=module.__name__, mutation=after), patch.object(
                Path, "read_bytes", lambda p: changed if p == self.path else original(p)
            ):
                errors = []
                if module is contrast:
                    observed = module.build_expected([], errors)
                else:
                    observed = module.observe(errors)
                    errors.extend(module.validate_observed(observed))
                self.assertEqual(observed, figures.load_json(module.RESULT))
                self.assertTrue(any(reason in error for error in errors), errors)

    def test_records_require_exact_bytes(self):
        for module in (contrast, geometry, identity):
            with self.subTest(module=module.__name__), patch.object(
                Path, "read_bytes", return_value=module.RESULT.read_bytes() + b" "
            ), self.assertRaisesRegex(ValueError, "differs from the draft"):
                figures.draft_record(module.RESULT)

    def test_no_writing_over_retained_evidence(self):
        for module in (contrast, geometry, identity):
            with self.subTest(module=module.__name__), patch.object(sys, "argv", ["test", "--write-result"]), \
                 patch.object(Path, "write_text", side_effect=AssertionError("overwrote a record")), \
                 redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as stop:
                module.main()
            self.assertEqual(stop.exception.code, 2)

    def test_current_style_is_checked_separately(self):
        original = Path.read_text

        def modified(path, *args, **kwargs):
            text = original(path, *args, **kwargs)
            return text.replace("--asi-", "--lost-") if path == identity.STYLES else text

        with patch.object(Path, "read_text", modified):
            errors = []
            identity.observe(errors)
        self.assertTrue(any("missing visual identity variables" in issue for issue in errors))

    def test_draft_replay_and_live_sources_pass_together(self):
        for module in (contrast, geometry, identity):
            output = io.StringIO()
            with self.subTest(module=module.__name__), patch.object(sys, "argv", ["test"]), \
                 redirect_stdout(output), patch.object(Path, "write_text", side_effect=AssertionError):
                module.main()
                self.assertIn("Historical metrics", output.getvalue())

    def test_replay_git_cannot_fetch_or_prompt(self):
        with patch("repository_custody.subprocess.run") as git:
            git.return_value.returncode = 0
            git.return_value.stdout = self.saved
            self.assertEqual(figures.historical_bytes(figures.REFERENCE, figures.PORTRAIT), self.saved)
            options = git.call_args.kwargs
            self.assertEqual(options["env"]["GIT_NO_LAZY_FETCH"], "1")
            self.assertEqual(options["env"]["GIT_ALLOW_PROTOCOL"], "")
            self.assertEqual(options["env"]["GIT_TERMINAL_PROMPT"], "0")
            self.assertGreater(options["timeout"], 0)
