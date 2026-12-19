"""Evaluate the same finite grid with two consumers and check the intended case."""
from dataclasses import replace
from itertools import product
from pathlib import Path
import subprocess
import unittest

from scripts.recovery_receipts import Write, Observation, admit


class RecoveryReceipts(unittest.TestCase):
    def test_lean_python_agreement(self):
        root = Path(__file__).resolve().parents[1]
        checked = subprocess.run(["lean", "--run", "../tests/recovery_receipts.lean"],
                                 cwd=root / "lean", text=True, capture_output=True,
                                 timeout=60, check=True)
        expected = []
        accepted = []
        write = Write(71, 201, 301, 11)
        for values in product((71, 72), (201, 202), (301, 302), (10, 11),
                              (11, 12), (False, True), (50, 51)):
            attempt, operation, target, version, now, independent, serial = values
            observed = Observation(Write(attempt, operation, target, version), serial, independent)
            next_used = admit(write, now, observed, (50,))
            expected.append(",".join(str(n).lower() for n in (*values, next_used is not None)))
            if next_used is not None:
                accepted.append(values)
                self.assertEqual((51, 50), next_used)
                self.assertIsNone(admit(write, now, observed, next_used))
                moved = replace(write, target=302)
                self.assertIsNone(admit(moved, now, replace(observed, seen=moved), next_used))
        self.assertEqual(accepted, [(71, 201, 301, 11, 11, True, 51)])
        self.assertEqual(checked.stdout.splitlines(), expected)

    def test_observed_identity_cannot_coerce_flags_and_numbers(self):
        write = Write(71, 201, 301, 1)
        receipt = Observation(write, 51, True)
        self.assertIsNone(admit(write, True, receipt, ()))
        self.assertIsNone(admit(write, 1, replace(receipt, independent=1), ()))
        self.assertIsNone(admit(write, 1, replace(receipt, serial=-1), ()))
