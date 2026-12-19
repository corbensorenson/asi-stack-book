"""A change to the standing decision date supplies no new evidence."""

from copy import deepcopy
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_evidence_quality_vectors as vectors
import validate_evidence_quality_vectors as check


class EvidenceDates(unittest.TestCase):
    def test_redating_the_register_cannot_refresh_evidence_or_rename_a_vector(self):
        current = vectors.build_registry()
        recorded = vectors.load(vectors.DISPOSITIONS)
        self.assertEqual(current["snapshot_date"], recorded["date"])
        original = vectors.load

        def redated(path):
            if path == vectors.DISPOSITIONS:
                return dict(recorded, date="2099-01-01")
            return original(path)

        with patch.object(vectors, "load", redated):
            later = vectors.build_registry()
        self.assertEqual(later, dict(current, snapshot_date="2099-01-01"))

    def test_local_evidence_needs_its_own_review_date(self):
        current = vectors.build_registry()
        local = next(row for row in current["vectors"]
                     if row["dimensions"]["reproducibility"]["state"] == "adjacent_local_replay")
        self.assertEqual(local["dimensions"]["recency"]["state"], "unknown")
        self.assertEqual(local["summary_support_state"], "argument")
        changed = deepcopy(current)
        changed["vectors"][current["vectors"].index(local)]["dimensions"]["recency"]["state"] = "dated_current"
        policy = vectors.load(vectors.POLICY)
        self.assertEqual(check.semantic_errors(current, current, policy), [])
        self.assertTrue(check.semantic_errors(changed, current, policy))
