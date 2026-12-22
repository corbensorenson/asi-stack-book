"""Exercise the archived feature readers without reopening any campaign."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


class FeaturePackets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import p4_m7_update_unlearning_common as common
        cls.c = common

    def inputs(self, version=""):
        base = ROOT / "experiments" / ("p4_update_unlearning" + version)
        corpus = base if not version else base.parent / "p4_update_unlearning_v2"
        return (base / "raw/features.pt", self.c.load_json(base / "raw/training_run.json"),
                self.c.load_json(corpus / "corpus.json")["rows"])

    def test_pinned_data_only(self):
        for version, shape in [("", (860, 896)), ("_v3", (870, 912))]:
            with patch.object(self.c.torch, "load", wraps=self.c.torch.load) as load:
                self.assertEqual(self.c.load_features(*self.inputs(version)).shape, shape)
                self.assertEqual(load.call_count, 1)
                self.assertEqual(load.call_args.kwargs, {"map_location": "cpu", "weights_only": True})

    def test_reject_before_deserialization(self):
        path, report, rows = self.inputs()
        with patch.object(self.c.torch, "load") as load:
            with self.assertRaisesRegex(ValueError, "provenance"):
                self.c.load_features(path, {}, rows)
            with self.assertRaisesRegex(ValueError, "provenance"):
                self.c.load_features(ROOT / "experiments/p4_update_unlearning_v2/raw/features.pt", report, rows)
            with patch.object(self.c, "FEATURE_LIMIT", 128), self.assertRaisesRegex(ValueError, "size"):
                self.c.load_features(path, report, rows)
            with patch.object(self.c.hashlib, "sha256") as sha, self.assertRaisesRegex(ValueError, "digest"):
                sha.return_value.hexdigest.return_value = "0" * 64
                self.c.load_features(path, report, rows)
            load.assert_not_called()

    def test_no_fallback_and_no_bad_tensor(self):
        path, report, rows = self.inputs()
        with patch.object(self.c.torch, "load", side_effect=TypeError("unsupported")) as load:
            with self.assertRaises(TypeError):
                self.c.load_features(path, report, rows)
            self.assertEqual(load.call_count, 1)
        # Intercept the restricted reader only after it accepts a pinned packet.
        torch = self.c.torch
        real = torch.load
        def malformed(*args, **kwargs):
            packet = real(*args, **kwargs)
            features = packet["features"]
            return mutate(packet, features)
        for mutate in (
            lambda p, f: {},
            lambda p, f: dict(p, record_ids=[]),
            lambda p, f: dict(p, model={}),
            lambda p, f: dict(p, features=f[:, 1:]),
            lambda p, f: dict(p, features=f.double()),
            lambda p, f: dict(p, features=f.fill_(float("nan"))),
        ):
            with patch.object(torch, "load", side_effect=malformed), self.assertRaises(ValueError):
                self.c.load_features(path, report, rows)

