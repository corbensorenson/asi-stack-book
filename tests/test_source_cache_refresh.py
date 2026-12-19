"""Exercise public cache custody with invented text and no network access."""

from contextlib import redirect_stdout
import io
import json
from pathlib import Path
from types import SimpleNamespace
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_tested_site_bundle as bundle
import cache_drive_sources as cache


class SourceCacheTests(unittest.TestCase):
    def setUp(self):
        self.root = root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.raw = root / "sources/raw/google_docs"
        self.manifest = root / "sources/cache/cache_manifest.json"
        self.inventory = root / "sources/source_inventory.json"
        self.inventory.parent.mkdir()
        self.rows = [{"id": name, "url": f"https://docs.google.com/document/d/{name}/edit"}
                     for name in ("one", "two", "other")]
        self.inventory.write_text(json.dumps(self.rows))
        self.enterContext(patch.multiple(cache, ROOT=root, INVENTORY=self.inventory, RAW_DIR=self.raw,
                                         MANIFEST=self.manifest))
        self.enterContext(redirect_stdout(io.StringIO()))
        self.body = b"reviewed"
        self.tool = self.enterContext(patch.object(cache, "capture", side_effect=self.export))

    def export(self, root, cmd, *, work, timeout):
        self.assertEqual(root, self.root)
        self.assertEqual(timeout, 12)
        self.assertIn("--max-filesize", cmd)
        self.assertEqual(cmd[1], "--disable")
        target = Path(cmd[cmd.index("--output") + 1])
        self.assertEqual(target.parent, work)
        target.write_bytes(self.body)
        return SimpleNamespace(stdout="200")

    def refresh(self, names=("one",), **options):
        args = dict(only=names, limit=None, force=False, check=False, sleep=0, timeout=7)
        return cache.refresh(SimpleNamespace(**(args | options)))

    def state(self):
        return {p: (p.stat().st_ino, p.stat().st_mtime_ns, p.read_bytes())
                for p in (self.root / "sources").rglob("*") if p.is_file()}

    def test_repeat_reuses_hashes_and_subset_preserves_other_records(self):
        self.assertEqual(self.refresh(("one", "two")), 0)
        data = json.loads(self.manifest.read_bytes())
        connector = {"id": "other", "cache_mode": "authenticated_drive_fetch", "status": "cached_existing"}
        data["records"].append(connector)
        self.manifest.write_text(json.dumps(data, indent=2) + "\n")
        before = self.state()
        self.assertEqual(self.refresh((), check=True), 0)
        self.assertEqual(self.refresh(("two",)), 0)
        self.assertEqual(self.tool.call_count, 2)
        self.assertEqual(self.refresh(force=True), 0)
        self.assertEqual(before, self.state())
        self.body = b"new"
        self.assertEqual(self.refresh(force=True), 0)
        self.assertEqual(json.loads(self.manifest.read_bytes())["records"][1:], data["records"][1:])
        self.assertEqual((self.raw / "one.txt").read_bytes(), self.body)
        self.assertEqual(list((self.root / "build").iterdir()), [])

    def test_refuse_late_edit_prior_edited_content_and_alias(self):
        self.refresh()
        path = self.raw / "one.txt"
        original = self.manifest.read_bytes()

        def change(*args, **kw):
            path.write_bytes(b"later edit")
            return self.export(*args, **kw)

        self.body = b"replacement"
        self.tool.side_effect = change
        with self.assertRaisesRegex(ValueError, "changed"):
            self.refresh(force=True)
        with self.assertRaisesRegex(ValueError, "unverified"):
            self.refresh(force=True)
        self.assertEqual(path.read_bytes(), b"later edit")
        self.assertEqual(original, self.manifest.read_bytes())
        (self.raw / "two.txt").symlink_to(path)
        with self.assertRaisesRegex(ValueError, "symlink"):
            self.refresh(("two",))
        self.assertEqual(self.tool.call_count, 2)

    def test_failed_auth_empty_oversized_and_timed_out_exports_keep_prior(self):
        self.refresh()
        before = self.state()
        for self.body in (b"Google Drive: Sign-in", b"", b"<html>not a document"):
            self.assertEqual(self.refresh(force=True), 1)
            self.assertEqual(self.state(), before)
        self.body = b"bytes above budget"
        with patch.object(cache, "MAX_BATCH", 5), self.assertRaisesRegex(ValueError, "oversized"):
            self.refresh(force=True)
        self.tool.side_effect = RuntimeError("timed_out")
        with self.assertRaisesRegex(RuntimeError, "timed_out"):
            self.refresh(force=True)
        self.assertEqual(self.state(), before)
        self.assertEqual(list((self.root / "build").iterdir()), [])

    def test_interrupt_after_raw_replacement_restores_both(self):
        self.refresh()
        before = self.state()
        exchange = bundle.exchange_directories
        self.body = b"new version"

        def fail_at_manifest(source, destination):
            if destination == self.manifest:
                self.assertEqual((self.raw / "one.txt").read_bytes(), self.body)
                raise KeyboardInterrupt
            exchange(source, destination)

        with patch.object(bundle, "exchange_directories", fail_at_manifest), self.assertRaises(KeyboardInterrupt):
            self.refresh(force=True)
        self.assertEqual(self.state(), before)
        self.assertEqual(list((self.root / "build").iterdir()), [])

    def test_cumulative_limit_reserved_paths_and_uncertain_stage(self):
        self.refresh()
        keep = self.raw / "two.txt.tmp"
        keep.write_bytes(b"earlier work")
        before = self.state()
        with patch.object(cache, "MAX_CACHE", 20), self.assertRaisesRegex(ValueError, "exhausted"):
            self.refresh(("two",))
        (self.root / "build/.source-cache-incomplete").mkdir()
        with self.assertRaisesRegex(ValueError, "interrupted"):
            self.refresh(("two",))
        self.assertEqual(self.state(), before)
        self.assertEqual(self.tool.call_count, 1)

    def test_filename_collision_stops_before_fetch(self):
        self.rows.append({"id": "ONE", "url": self.rows[0]["url"]})
        self.inventory.write_text(json.dumps(self.rows))
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            self.refresh()
        self.tool.assert_not_called()
