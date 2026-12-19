"""Fast saved-data checks. No retraining or package beyond Python is required."""
from copy import deepcopy
from pathlib import Path
import subprocess
import sys
import unittest

from experiments.neural_architecture_diagnostics import verify


class TeachingReplay(unittest.TestCase):
    def test_pinned_inputs(self):
        subprocess.run([sys.executable, str(Path(verify.__file__))], check=True, capture_output=True)

    def test_missing_duplicate_or_changed_seed_fails(self):
        record = verify.load(verify.HERE / "digits/scale_probe_results.json")
        for mutation in ("missing", "duplicate", "score", "gradient", "split"):
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                copy = deepcopy(record)
                rows = copy["runs"]
                if mutation == "missing":
                    rows.pop()
                elif mutation == "duplicate":
                    rows[0] = rows[1]
                elif mutation == "score":
                    rows[0]["correct"]["trained_low"] += 1
                elif mutation == "gradient":
                    rows[0]["gradient_norms"]["random_high"]["ratio"] *= 2
                else:
                    copy["sha256"]["indices"] = "0" * 64
                verify.check_scale(record, copy)

    def test_legacy_timer_cannot_be_used_as_the_corrected_measurement(self):
        record = verify.load(verify.HERE / "results.json")
        copy = deepcopy(record)
        for row in copy["runs"]:
            row["midpoint_evaluation_seconds"] = 0
        with self.assertRaisesRegex(ValueError, "midpoint"):
            verify.check_replay(record, copy, digits=False)
