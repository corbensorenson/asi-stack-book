"""Exercise the exact C2 protocol binding without creating a claim proposal."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import validate_c2_exit_ladder_preregistration as review
from repository_custody import historical_bytes


class Freeze(unittest.TestCase):
    def setUp(self):
        self.raw = review.PROTOCOL.read_bytes()

    def test_original_commit_and_current_bytes(self):
        original = historical_bytes("d85a1b14fd7f4277a0deb1db22b30f605f3579a8",
                                    review.PROTOCOL.relative_to(review.ROOT).as_posix())
        self.assertEqual(original, self.raw)
        self.assertEqual(review.failures(json.loads(original)), [])

    def rejected(self, data):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "protocol.json"
            path.write_bytes(data)
            with patch.object(review, "PROTOCOL", path), self.assertRaisesRegex(SystemExit, "first main freeze"):
                review.main()
            self.assertEqual(path.read_bytes(), data)

    def test_silent_policy_rewrites(self):
        mutations = [
            ("proposal_selection", "admission_rule",
             "Admit any convenient prior decision despite knowing the disposition and score beforehand."),
            ("routes", "contract",
             "Always accept a proposed claim based on a matching title and ignore the evidence packet."),
            ("dispositions", "inconclusive",
             "Report every invalid instrument as a success and promote the claim on publication."),
            ("paths", "injected_identity_mismatch",
             "Keep the correct claim identity in every test and report no mismatches."),
            ("controls", "positive",
             "The direct route may fail even when a proposal is valid and supported by the evidence."),
        ]
        for section, key, changed in mutations:
            with self.subTest(section=section):
                data = json.loads(self.raw)
                target = data[section][2] if section == "routes" else data[section]
                target[key] = changed
                self.assertTrue(review.failures(data))
                self.rejected((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode())

    def test_parsing_can_hide_drift(self):
        for raw in (self.raw + b"\n", self.raw.replace(b"{", b'{"proposal_admitted":true,', 1)):
            self.assertEqual(json.loads(raw), json.loads(self.raw))
            self.rejected(raw)


if __name__ == "__main__":
    unittest.main()
