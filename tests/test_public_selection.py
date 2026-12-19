"""Selection of existing public copies, independent of local manuscript intake."""

from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_tested_site_bundle as bundle
import sync_paper_library as library


def identity(data):
    return {"bytes": len(data), "sha256": sha256(data).hexdigest()}


class PublicSelection(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.site = self.root / "rendered"
        self.asset = "papers/assets/example/figures/chart.png"
        self.source = "papers/source/example.md"
        self.pdf = "papers/source/example.pdf"
        self.files = {self.asset: b"chart", self.source: b"manuscript", self.pdf: b"paper"}
        for name, data in self.files.items():
            path = self.site / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        self.record = {"source_id": "example", **identity(self.files[self.source]), "published_assets": [
            {"path": name, **identity(data)} for name, data in self.files.items() if name != self.source
        ]}
        self.approved = library.publication_files([self.record], {})

    def test_receipt_and_explicit_supplements(self):
        r = {"source_id": "example", "published_assets": self.record["published_assets"]}
        selections = library.publication_files([r], {"example": identity(self.files[self.source])})
        self.assertEqual(self.approved, selections)
        self.assertEqual(set(self.files), set(selections))
        self.assertEqual(library.paper_file_errors(self.site, selections), [])

    def test_identity_is_bound_to_the_paper(self):
        for path in (self.pdf, "papers/source/different.pdf", "papers/assets/other/figures/chart.png",
                     "papers/assets/example/figures/more/chart.png"):
            item = dict(self.record["published_assets"][0], path=path)
            changed = dict(self.record, published_assets=[item, self.record["published_assets"][1]])
            with self.subTest(path=path), self.assertRaises(ValueError):
                library.publication_files([changed], {})

    def test_changed_or_missing_copy(self):
        for name, data in self.files.items():
            with self.subTest(name=name):
                path = self.site / name
                path.write_bytes(b"x" * len(data))
                self.assertIn(name, " ".join(library.paper_file_errors(self.site, self.approved)))
                path.unlink()
                self.assertIn(name, " ".join(library.paper_file_errors(self.site, self.approved)))
                path.write_bytes(data)

    def test_undeclared_file_and_metadata(self):
        for name in ("papers/assets/unlisted/chart.png", "papers/source/other.txt",
                     "papers/assets/.DS_Store", "papers/source/other.pdf"):
            path = self.site / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"unselected")
            with self.subTest(name=name):
                self.assertIn(name, " ".join(library.paper_file_errors(self.site, self.approved)))
            path.unlink()

    def test_link_cannot_substitute_for_a_copy(self):
        path = self.site / self.pdf
        outside = self.root / "another.pdf"
        path.rename(outside)
        path.symlink_to(outside)
        self.assertIn(self.pdf, " ".join(library.paper_file_errors(self.site, self.approved)))

    def test_public_resources_have_explicit_names(self):
        records = library.load_json(library.MANIFEST)["records"]
        approved = library.approved_downloads()
        config = library.QUARTO_CONFIG.read_text()
        listed = config.split("  resources:\n", 1)[1].split("  render:\n", 1)[0]
        selected = [json.loads(s.strip().removeprefix("- ")) for s in listed.splitlines()]
        self.assertCountEqual(selected, ["library-filter.js", *(k.removeprefix("papers/") for k in approved)])
        manuscripts = {f"papers/source/{r['source_id']}.md" for r in records}
        attachments = {a["path"] for r in records for a in r.get("published_assets", [])}
        self.assertEqual(len(manuscripts), len(records))
        self.assertFalse(manuscripts & attachments)
        self.assertEqual(set(approved), manuscripts | attachments)

    def test_library_intro_tracks_project_addition(self):
        from sync_public_trust_metrics import update_library
        records = library.load_json(library.MANIFEST)["records"]
        added = [*records, {"source_id": "example", "lineage_role": "project_working_paper"}]
        for name in ("index.qmd", "README.md"):
            path = library.ROOT / name
            text = path.read_text()
            self.assertEqual(update_library(text, records, path), text)
            changed = update_library(text, added, path)
            self.assertIn(f"{len(added)} entries", changed)
            self.assertIn(f"{len(library.paper_groups(added)[2])} project working papers", changed)
            self.assertEqual(update_library(changed, records, path), text)

    def test_extra_resource_prevents_bundle_copy(self):
        status = self.site / bundle.STATUS_PATH
        status.parent.mkdir(parents=True)
        status.write_text(json.dumps({"source_commit": "a" * 40}))
        (self.site / "papers/source/extra.csv").write_bytes(b"outside selection")
        output = self.root / "bundle"
        for path in list(self.site.rglob("*")):
            if path.is_file():
                copy = self.site / "latest" / path.relative_to(self.site)
                copy.parent.mkdir(parents=True, exist_ok=True)
                copy.write_bytes(path.read_bytes())
        with patch.object(library, "approved_downloads", return_value=self.approved), \
             patch.object(bundle.shutil, "copytree") as copytree:
            with self.assertRaisesRegex(ValueError, "extra.csv"):
                bundle.build_bundle(self.site, output, allow_local=True)
            copytree.assert_not_called()
        self.assertFalse(output.exists())


class PaperInstallation(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        paths = ("MANIFEST", "INVENTORY", "STRUCTURE", "CLOSURE", "RECEIPTS", "INDEX", "QUARTO_CONFIG")
        locations = {name: self.root / getattr(library, name).relative_to(library.ROOT) for name in paths}
        self.enterContext(patch.multiple(library, ROOT=self.root, **locations))
        self.manuscript = b"Example\n![Chart](figures/chart.png)\n"
        self.figure = self.root / "papers/assets/example/figures/chart.png"
        self.download = self.root / "papers/source/example.md"
        self.stage = self.root / "build/.paper-library-incomplete"
        source = "sources/raw/example.md"
        asset_root = "sources/raw/example"
        record = {"source_id": "example", "document_class": "paper_or_architecture_source",
                  "canonical_source": source, "canonical_asset_root": asset_root,
                  "published_assets": [{"path": self.figure.relative_to(self.root).as_posix(), **identity(b"chart")}],
                  **identity(self.manuscript)}
        for path, value in {
            library.MANIFEST: {"schema_version": "asi_stack.paper_library.v1", "records": [record]},
            library.INVENTORY: [{"id": "example", "title": "Example"}],
            library.CLOSURE: {"records": []}, library.RECEIPTS: {"records": []},
            library.STRUCTURE: {"parts": []}, self.root / "products/research_studies.json": {"studies": []},
            self.root / source: self.manuscript, self.root / asset_root / "figures/chart.png": b"chart",
            self.root / "sources/source_notes/example.md": b"Source note",
        }.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(value if isinstance(value, bytes) else json.dumps(value).encode())

    def test_clean_second_run_and_mismatched_copy(self):
        self.assertEqual(library.synchronize(False), [])
        self.assertEqual(library.synchronize(True), [])
        self.assertEqual(self.figure.read_bytes(), b"chart")
        self.assertEqual(self.download.read_bytes(), self.manuscript)
        with patch.object(bundle, "exchange_directories", side_effect=AssertionError), \
             patch.object(bundle, "install_directory_noreplace", side_effect=AssertionError):
            self.assertEqual(library.synchronize(False), [])
        self.download.write_bytes(b"manual edit")
        self.assertIn("manifest identity", str(library.synchronize(False)))
        self.assertEqual(self.download.read_bytes(), b"manual edit")

    def test_failure_at_config_rolls_back_all_additions(self):
        install = bundle.install_directory_noreplace

        def fail_last(source, target):
            if target == library.QUARTO_CONFIG:
                self.assertTrue(self.figure.is_file() and self.download.is_file() and library.INDEX.is_file())
                raise OSError("config failure")
            install(source, target)

        with patch.object(bundle, "install_directory_noreplace", fail_last):
            self.assertIn("config failure", str(library.synchronize(False)))
        self.assertEqual(list(library.INDEX.parent.iterdir()), [library.MANIFEST])
        self.assertFalse(self.stage.exists())

    def test_unavailable_supplement_or_budget_failure_cannot_start_installation(self):
        with patch.object(library, "MAX_LIBRARY_BYTES", 1):
            self.assertTrue(library.synchronize(False))
        data = json.loads(library.MANIFEST.read_bytes())
        data["records"][0]["published_assets"].append({"path": "papers/source/example.pdf", **identity(b"paper")})
        library.MANIFEST.write_text(json.dumps(data))
        self.assertIn("missing approved", str(library.synchronize(False)))
        self.assertEqual(list(library.INDEX.parent.iterdir()), [library.MANIFEST])

    def test_interrupted_stage_and_concurrent_edit(self):
        self.stage.mkdir(parents=True)
        for check in (True, False):
            self.assertIn("interrupted", str(library.synchronize(check)))
        self.stage.rmdir()
        candidate = library.candidate

        def edit(**kwargs):
            files = candidate(**kwargs)
            library.INDEX.write_text("keep my edits")
            return files

        with patch.object(library, "candidate", edit):
            self.assertIn("changed during generation", str(library.synchronize(False)))
        self.assertEqual(library.INDEX.read_text(), "keep my edits")
        self.assertFalse(self.download.exists())
