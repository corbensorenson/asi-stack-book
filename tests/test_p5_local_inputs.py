"""Test local custody diagnostics with small temporary objects, never real weights."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check_p5_local_inputs as probe


class LocalInputs(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.model = {"repository": "a/b", "snapshot_commit": "one",
                      "file_sha256": {"weights": sha256(b"a").hexdigest()}}
        self.folder = self.root / "models--a--b/snapshots/one"
        self.folder.mkdir(parents=True)
        self.link = self.folder / "weights"
        self.blob = self.root / "blob"
        self.link.symlink_to(self.blob)

    def test_cache_priority(self):
        env = {"HF_HUB_CACHE": "/a", "HUGGINGFACE_HUB_CACHE": "/b", "HF_HOME": "/c",
               "XDG_CACHE_HOME": "/d"}
        for k, expected in zip(list(env), ("/a", "/b", "/c/hub", "/d/huggingface/hub"), strict=True):
            self.assertEqual(probe.cache(env), Path(expected))
            del env[k]

    def test_wrong_snapshot_missing_mismatch_and_exact(self):
        def actual():
            return probe.inspect_snapshot(self.root, self.model)["weights"]
        self.assertEqual(actual(), "missing")
        self.blob.write_bytes(b"a")
        self.assertEqual(actual(), "matched")
        self.assertEqual(probe.inspect_snapshot(self.root, dict(self.model, snapshot_commit="two")),
                         {"weights": "missing"})
        self.blob.write_bytes(b"b")
        self.assertEqual(actual(), "wrong digest")

    def test_no_execution_and_no_task_data(self):
        record = "preregistration.json"
        (self.root / record).write_bytes((probe.BASE / record).read_bytes())
        (self.root / probe.AMENDMENT).write_bytes((probe.BASE / probe.AMENDMENT).read_bytes())
        data = json.loads((self.root / record).read_bytes())
        custody = dict(campaign_id=data["campaign_id"], development_task_ids=[],
                       heldout_task_ids=["never disclose this"])
        (self.root / "intake_custody.json").write_text(json.dumps(custody))
        with patch.object(probe, "version", return_value=None), patch.object(probe.subprocess, "run") as launch:
            row = probe.status(self.root, False, self.root)
            launch.assert_not_called()
        self.assertEqual(len(row["issues"]), 4)
        self.assertEqual(row["unverified_pinned_file_bytes"], 2_278_969_697)
        self.assertEqual(row["local_snapshot_bytes"], 2_278_969_697)
        self.assertTrue(row["defer_acquisition_until_development"])
        files = dict.fromkeys(probe.amendment()["snapshot_bytes"], "matched")
        files["config.json"] = "wrong digest"
        with patch.object(probe, "inspect_snapshot", return_value=files):
            partial = probe.status(self.root, True, self.root)
        self.assertEqual(partial["unverified_pinned_file_bytes"], 938)
        self.assertEqual(row["intake_counts"], {"development": 0, "heldout": 1})
        self.assertNotIn("never disclose", json.dumps(row))
        self.assertNotIn(str(self.root), json.dumps(row))
        effective = probe.effective_protocol(self.root)
        self.assertEqual(effective["service"].pop("model_custody"), probe.amendment()["model_custody"])
        data["service"].pop("model_custody")
        self.assertEqual(data, effective)
        (self.root / probe.AMENDMENT).write_text("{}")
        with self.assertRaisesRegex(ValueError, "amendment changed"):
            probe.status(self.root, True, self.root)
        (self.root / record).write_text("{}")
        with self.assertRaisesRegex(ValueError, "protocol changed"):
            probe.status(self.root, True, self.root)


class AdmissionInventory(unittest.TestCase):
    def test_only_the_exact_public_receipt_can_be_staged(self):
        import validate_p5_natural_task_admission as admission
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            receipt = root / admission.RECEIPT.relative_to(admission.ROOT)
            for item in admission.RECEIPTS:
                dest = root / item.relative_to(admission.ROOT)
                dest.parent.mkdir(parents=True)
                dest.write_bytes(item.read_bytes())
            baseline = admission.RECEIPT.read_bytes()
            receipt.write_bytes(baseline)
            admission.check_inventory(root)
            for unexpected in (receipt.parent / "extra", receipt.parent.parent / "orphan",
                               receipt.parents[2] / "intake_custody.json.admission.lock"):
                with self.subTest(unexpected=unexpected.name):
                    unexpected.touch()
                    with self.assertRaises(ValueError):
                        admission.check_inventory(root)
                    unexpected.unlink()
            receipt.write_bytes(baseline + b" ")
            with self.assertRaises(ValueError):
                admission.check_inventory(root)
            receipt.unlink()
            receipt.symlink_to(admission.RECEIPT)
            with self.assertRaises(ValueError):
                admission.check_inventory(root)

    def test_chronological_chain_cannot_be_reordered_or_truncated(self):
        import validate_p5_natural_task_admission as admission
        with patch.object(admission, "RECEIPTS", dict(reversed(admission.RECEIPTS.items()))):
            with self.assertRaisesRegex(ValueError, "chain"):
                admission.live_custody()
        missing = dict(admission.RECEIPTS)
        missing.popitem()
        with patch.object(admission, "RECEIPTS", missing):
            with self.assertRaisesRegex(ValueError, "inventory"):
                admission.live_custody()

    def test_reject_unrecognized_envelope_before_parsing_or_launch(self):
        import recheck_p5_development as development
        with TemporaryDirectory() as tmp:
            bogus = Path(tmp) / "bogus"
            bogus.write_bytes(b"invalid data")
            with patch("admit_p5_natural_task.verify_candidate") as verify:
                with self.assertRaisesRegex(ValueError, "wrong development envelope"):
                    development.check_source(Path(tmp), bogus, Path("unused"))
                verify.assert_not_called()

    def test_stage_separates_operation_screen_from_failed_probe(self):
        import recheck_p5_development as development
        self.assertEqual(development.verify_probes(), [3, 6])
        with patch.object(development, "SCREEN", development.OPERATIONS):
            with self.assertRaisesRegex(ValueError, "screen or register"):
                development.verify_probes()

    def test_later_assignment_cannot_replace_the_operation_screen_register(self):
        import recheck_p5_development as development
        import validate_p5_natural_task_admission as admission
        with patch.object(development, "REPLAY_REGISTER", admission.CUSTODY):
            with self.assertRaisesRegex(ValueError, "screen or register"):
                development.verify_probes()
        with patch.object(admission, "CUSTODY", development.REPLAY_REGISTER):
            with self.assertRaisesRegex(ValueError, "live custody"):
                admission.live_custody()

    def test_live_assignment_cannot_disappear_into_july_replay(self):
        import validate_p5_natural_task_admission as admission
        live = admission.live_custody()
        self.assertEqual((live["task_content_opened"], len(live["heldout_task_ids"])), (3, 6))
        with patch.object(admission, "CUSTODY", admission.JULY):
            with self.assertRaises(ValueError):
                admission.live_custody()


if __name__ == "__main__":
    unittest.main()
