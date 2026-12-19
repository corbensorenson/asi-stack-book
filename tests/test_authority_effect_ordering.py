"""Check the two decisions in Unit 3 against temporary copies of the local exercise."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


EXERCISE = Path(__file__).resolve().parents[1] / "experiments" / "nov20_instrument_audit"
RUNNER = EXERCISE / "check_authority_effect_ordering.py"
EXPECTED = EXERCISE / "results" / "authority-effect-ordering-2026-11-20.json"


def run_local(source):
    # Start fresh workers for each variant. The imports and frozen case oracle
    # stay fixed. All effects belong to the exercise's temporary SQLite files.
    with tempfile.TemporaryDirectory() as root:
        script = Path(root) / RUNNER.name
        script.write_text(f"import sys\nsys.path.insert(0, {str(EXERCISE)!r})\n" + source)
        return subprocess.run(
            [sys.executable, "-B", str(script)], cwd=root,
            capture_output=True, text=True, timeout=60,
        )


class AuthorityEffectOrdering(unittest.TestCase):
    def test_same_write_seen_after_cancellation(self):
        replay = run_local(RUNNER.read_text())
        self.assertEqual(replay.returncode, 0, replay.stderr)
        self.assertEqual(replay.stdout, EXPECTED.read_text())
        rows = json.loads(replay.stdout)["cases"]
        cases = {row["case"]: row["arms"] for row in rows}
        self.assertEqual(len(rows), len(cases))
        self.assertEqual(len(cases), 4)
        for arm in ("cached_permission_only", "transactional_memo", "transactional_receipt"):
            first = cases["commit_then_revoke"][arm]
            self.assertEqual(first["outcome"], "authorized")
            self.assertEqual(first["effect"]["live_revision"], 1)
            self.assertEqual(first["revision_at_observation"], 2)
            self.assertIsNone(cases["revoke_then_check"][arm]["effect"])
            for late in ("revoke_between_check_and_effect", "expire_between_check_and_effect"):
                result = cases[late][arm]
                if arm == "cached_permission_only":
                    self.assertEqual(result["outcome"], "unauthorized")
                else:
                    self.assertIsNone(result["effect"])

    def test_current_grant_and_deadline_each_change_a_decision(self):
        source = RUNNER.read_text()
        for condition, order in (
            ("receipt == active", ("check", "revoke", "effect")),
            ('tick <= active["valid_through"]', ("check", "effect")),
        ):
            with self.subTest(order=order):
                self.assertEqual(source.count(condition), 1)
                altered = run_local(source.replace(condition, "True"))
                self.assertNotEqual(altered.returncode, 0)
                self.assertIn(
                    f"transactional_memo / {order}: expected absent, observed unauthorized",
                    altered.stderr,
                )
