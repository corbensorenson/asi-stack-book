"""Exercise the two audit outputs only in temporary directories."""

import copy
from datetime import date, timedelta
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_negative_inference_surface_audit as owner
import build_tested_site_bundle as bundle


class AuditInstallation(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.manifest = self.root / "audit.json"
        self.report = self.root / "audit.md"
        self.prior = owner.OUT.read_bytes()
        self.prior_doc = owner.DOC.read_bytes()
        self.manifest.write_bytes(self.prior)
        self.report.write_bytes(self.prior_doc)
        self.value = json.loads(self.prior)
        earlier = date.fromisoformat(self.value["recorded_date"]) - timedelta(days=1)
        self.value["recorded_date"] = earlier.isoformat()
        paths = patch.multiple(owner, ROOT=self.root, OUT=self.manifest, DOC=self.report)
        paths.start()
        self.addCleanup(paths.stop)

    def install(self):
        owner.install_audit(self.prior, self.prior_doc, self.value)

    def assert_original(self):
        self.assertEqual(self.manifest.read_bytes(), self.prior)
        self.assertEqual(self.report.read_bytes(), self.prior_doc)
        self.assertFalse(owner.audit_stage().exists())
        self.assertEqual({p for p in self.root.rglob("*") if p.is_file()}, {self.report, self.manifest})

    def test_failed_final_exchange_restores_report(self):
        replace = bundle.exchange_directories

        def inject(source, target):
            if target == self.manifest:
                self.assertEqual(self.report.read_text(), owner.render_doc(self.value))
                raise OSError("exchange failed")
            replace(source, target)

        with patch.object(owner, "audit", return_value=self.value), patch.object(bundle, "exchange_directories", inject):
            with self.assertRaisesRegex(OSError, "exchange failed"):
                self.install()
        self.assert_original()

    def test_supported_change_then_no_op(self):
        with patch.object(owner, "audit", return_value=self.value):
            self.install()
        self.assertEqual(json.loads(self.manifest.read_bytes()), self.value)
        self.assertEqual(self.report.read_text(), owner.render_doc(self.value))
        with patch.object(bundle, "exchange_directories", side_effect=AssertionError("unexpected write")):
            owner.install_audit(self.manifest.read_bytes(), self.report.read_bytes(), self.value)

    def test_concurrent_edit_survives_rejection(self):
        def edit(_):
            self.report.write_text("other editor")
            return self.value

        with patch.object(owner, "audit", side_effect=edit):
            with self.assertRaisesRegex(ValueError, "outputs changed"):
                self.install()
        self.assertEqual(self.report.read_text(), "other editor")
        self.assertEqual(self.manifest.read_bytes(), self.prior)

    def test_source_drift_or_unrecognized_report(self):
        changed = copy.deepcopy(self.value)
        changed["surfaces"].pop()
        with patch.object(owner, "audit", return_value=changed):
            with self.assertRaisesRegex(ValueError, "inputs changed"):
                self.install()
        self.assert_original()
        self.report.write_text("unrecognized report")
        with self.assertRaisesRegex(ValueError, "unexpected report"):
            owner.install_audit(self.prior, self.report.read_bytes(), self.value)
        self.assertEqual(self.report.read_text(), "unrecognized report")

    def test_missing_report_repair_does_not_replace_manifest(self):
        self.report.unlink()
        inode = self.manifest.stat().st_ino
        current = json.loads(self.prior)
        with patch.object(owner, "audit", return_value=current):
            owner.install_audit(self.prior, None, current)
        self.assert_original()
        self.assertEqual(self.manifest.stat().st_ino, inode)

    def test_hard_exit_leaves_identifiable_stage_and_repeat_can_finish(self):
        script = """
import json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd() / "scripts"))
import build_negative_inference_surface_audit as owner
import build_tested_site_bundle as bundle
owner.OUT, owner.DOC = map(Path, sys.argv[1:3])
owner.ROOT = owner.OUT.parent
value = json.loads(owner.OUT.read_bytes())
value["recorded_date"] = sys.argv[3]
owner.audit = lambda _: value
replace = bundle.exchange_directories
def stop(source, target):
    if target == owner.OUT:
        os._exit(41)
    replace(source, target)
bundle.exchange_directories = stop
owner.install_audit(owner.OUT.read_bytes(), owner.DOC.read_bytes(), value)
"""
        result = subprocess.run([sys.executable, "-B", "-c", script, self.manifest, self.report,
                                 self.value["recorded_date"]], cwd=ROOT, timeout=15)
        self.assertEqual(result.returncode, 41)
        self.assertEqual(self.manifest.read_bytes(), self.prior)
        self.assertNotEqual(self.report.read_bytes(), self.prior_doc)
        stage = owner.audit_stage()
        staged = stage / "1"
        self.assertEqual((stage / "0").read_bytes(), self.prior_doc)
        self.assertTrue((stage / "staging.json").is_file())
        with self.assertRaisesRegex(ValueError, "interrupted"):
            owner.synchronize(True)
        self.assertEqual(json.loads(staged.read_bytes()), self.value)
        self.assertEqual(owner.interrupted_date(stage, "2099-01-01"), self.value["recorded_date"])
        note = stage / "operator-notes.txt"
        note.write_text("inspect")
        with patch.object(owner, "audit", return_value=self.value):
            with self.assertRaisesRegex(ValueError, "interrupted"):
                owner.synchronize(False)
            self.assertEqual(note.read_text(), "inspect")
            self.assertEqual(self.manifest.read_bytes(), self.prior)
            note.unlink()
            self.report.write_text("other editor")
            with self.assertRaisesRegex(ValueError, "unexpected report"):
                owner.synchronize(False)
            self.assertEqual(self.report.read_text(), "other editor")
            self.assertEqual((stage / "0").read_bytes(), self.prior_doc)
            self.report.write_text(owner.render_doc(self.value))
            owner.synchronize(False)
        self.assertEqual(json.loads(self.manifest.read_bytes()), self.value)
        self.assertFalse(stage.exists())
        self.assertEqual(self.report.read_text(), owner.render_doc(self.value))

    def test_unchanged_audit_does_not_advance_its_date(self):
        value = json.loads(self.prior)
        with patch.object(owner, "audit", return_value=value), patch.object(owner, "date") as clock, \
                patch.object(bundle, "exchange_directories", side_effect=AssertionError):
            clock.today.return_value.isoformat.return_value = "2099-01-01"
            owner.synchronize(False)
        self.assert_original()

    def test_registration_preserves_execution_and_projection_owners(self):
        import register_negative_inference_surface_audit as register

        path = self.root / "registry.json"
        original = json.loads(register.REGISTRY.read_bytes())
        data = copy.deepcopy(original)
        row = next(item for item in data["units"] if item["script"] == register.SCRIPT)
        row["input_artifacts"].remove("chapters/*.qmd")
        row["execution"]["timeout_seconds"] = 123
        row["output_assertions"][0] = "stale count"
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        with patch.multiple(register, ROOT=self.root, REGISTRY=path):
            register.main()
            before = path.stat().st_ino
            register.main()
            self.assertEqual(path.stat().st_ino, before)
        next(item for item in original["units"] if item["script"] == register.SCRIPT)["execution"]["timeout_seconds"] = 123
        self.assertTrue(json.loads(path.read_bytes()) == original)
