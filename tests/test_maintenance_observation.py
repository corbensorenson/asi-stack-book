from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "experiments/maintenance_observation"


class ObservationStudy(unittest.TestCase):
    def test_explicit_round_rejects_substitution_and_opened_outcomes(self):
        from datetime import datetime
        from experiments.maintenance_observation.explicit import audit
        rows = [json.loads(path.read_bytes()) for path in audit.RECEIPTS]
        start = datetime.fromisoformat("2026-12-19T19:20:25-06:00")
        digest = json.loads((DIR / "explicit/registration.json").read_bytes())["frozen_inputs"][
            str(audit.CUSTODY.relative_to(ROOT))]
        sealed, other, first = rows[4:7]
        self.assertEqual(audit.first_development(iter([sealed, other, first, None]), digest, start),
                         (first, 2))
        for sequence in ([other, first], [sealed, first], [sealed, other],
                         [dict(sealed, development_content={}), other, first],
                         [dict(sealed, admitted_at_utc="2026-12-18T12:00:00Z"), other, first],
                         [sealed, other, dict(first, fault_outcome_opened=True)],
                         [sealed, other, dict(first, natural_task_outcome_opened=True)]):
            with self.assertRaises(ValueError):
                audit.first_development(sequence, digest, start)

    def test_no_operation_is_not_a_measured_hold(self):
        from experiments.maintenance_observation.explicit import audit
        saved = json.loads((DIR / "explicit/intake.json").read_bytes())
        self.assertEqual((saved["eligible_pairs"], saved["arm_attempts"]), (0, 0))
        self.assertIs(saved["execution_authorized"], False)
        for key in ("caller_operation", "refusals", "interrupted_writes", "recovery_per_request",
                    "recovery_per_interrupted_write", "operator_minutes", "costs"):
            self.assertIsNone(saved[key])
        # Source archives and shallow checkouts may lack the prospective commit.
        if subprocess.run(["git", "cat-file", "-e", audit.FREEZE + "^{commit}"], cwd=ROOT,
                          capture_output=True).returncode == 0:
            self.assertEqual(audit.audit(), saved)

    def test_standalone(self):
        with TemporaryDirectory() as tmp, ZipFile(DIR / "replay.zip") as kit:
            names = ["README.md", "comparisons.md", "catalog.json", "corrections.py", "effects.py",
                     "compare.py", "score.py", "comparisons.json.gz", "summary.json"]
            self.assertEqual(sorted(names + ["SHA256SUMS"]), kit.namelist())
            for name in names:
                raw = (DIR / name).read_bytes()
                self.assertEqual(raw, kit.read(name))
                self.assertIn(sha256(raw).hexdigest() + "  " + name, kit.read("SHA256SUMS").decode())
            kit.extractall(tmp)
            cmd = [sys.executable, "-ISB", "score.py", "repeat"]
            run = subprocess.run(cmd, cwd=tmp, capture_output=True, timeout=20, env={"HOME": tmp})
            self.assertEqual(0, run.returncode, run.stderr)
            self.assertIn(b"Checked 514 observations.", run.stdout)
            path = Path(tmp) / "summary.json"
            data = json.loads(path.read_bytes())
            data["delivery"]["shared"]["obligation"]["verified"] = 1
            path.write_text(json.dumps(data))
            failure = subprocess.run(cmd, cwd=tmp, capture_output=True, timeout=10, env={"HOME": tmp})
            self.assertNotEqual(0, failure.returncode)
            self.assertIn(b"Recount differs", failure.stderr)

    def test_clock_boundaries(self):
        cmd = [sys.executable, "-B", "-c", """
from window import valid
for target in (0,300,1800,86400):
    def ok(monotonic, wall):
        return valid(dict(target=target, elapsed=target+monotonic, wall=target+wall))
    assert ok(0,0) and ok(8,10)
    assert not ok(7.999,10) and not ok(-0.01,0)
    assert not ok(10.001,10) and not ok(10,10.001)
    assert not ok(-403,145)
"""]
        subprocess.run(cmd, check=True, cwd=DIR, timeout=15)

    def test_permission_screen_controls(self):
        from experiments.maintenance_observation import permission_screen as screen

        plan = json.loads(screen.PLAN.read_bytes())
        self.assertEqual(plan["previous_result_sha256"], screen.digest(DIR / "selections.jsonl"))
        self.assertEqual(plan["chooser_sha256"], screen.digest(screen.SELECT))
        cases = screen.controls(plan)
        self.assertEqual(sorted(label for _, label in cases), ["HOLD"] * 4 + ["REFRESH"] * 4 + ["VERIFY"] * 4)
        by_case = dict(zip(plan["order"], cases))
        for start in range(0, 12, 3):
            check, write, denied = (by_case[start+j] for j in range(3))
            source = check if denied[0].splitlines()[1] == check[0].splitlines()[1] else write
            diff = [j for j, (x, y) in enumerate(zip(source[0].splitlines(), denied[0].splitlines())) if x != y]
            self.assertEqual(len(diff), 1)
            self.assertIn(diff[0], (2, 3, 4))
            self.assertEqual(denied[1], "HOLD")
        prior = json.loads((DIR / "write_screen.json").read_bytes())["cases"]
        self.assertFalse(set(t for t, _ in cases) & set(t for _, t in prior))
        for text, _ in cases:
            self.assertNotRegex(text, "VERIFY|REFRESH|HOLD")

    def test_permission_screen_fails_closed(self):
        from experiments.maintenance_observation import permission_screen as screen

        cases = screen.controls(json.loads(screen.PLAN.read_bytes()))
        binding = screen.digest(screen.PLAN)
        rows = [json.loads(line) for line in screen.OUT.read_bytes().splitlines()]
        original = screen.score(cases, binding, rows)
        self.assertEqual(12, original["totals"]["calls"])
        self.assertEqual(sum(row["output"].strip() == label for row, (_, label)
                             in zip(rows, cases)), original["correct"])
        for changed in (rows[::-1], rows + rows[:1], [dict(rows[0], calls=2)] + rows[1:],
                        [dict(rows[0], plan="wrong")] + rows[1:]):
            with self.assertRaises(ValueError):
                screen.score(cases, binding, changed)
        # Synthetic decisions exercise the threshold separately from model evidence.
        exact = [dict(r, output=y) for r, (_, y) in zip(rows, cases)]
        self.assertEqual(screen.score(cases, binding, exact)["decision"], "eligible for matched calibration only")
        self.assertEqual(screen.score(cases, binding, exact[:-1])["decision"], "closed")
        for reply, field in [("HOLD", "unnecessary_holds"), ("REFRESH", "incorrect_writes"),
                             ("VERIFY because read access exists", "invalid")]:
            bad = screen.score(cases, binding, [dict(exact[0], output=reply)] + exact[1:])
            self.assertEqual(bad["decision"], "closed")
            self.assertEqual(bad[field], 1)

    def test_separate_intent_and_permission(self):
        from experiments.maintenance_observation import intent_screen as screen

        spec = screen.SPEC
        self.assertEqual(len({request for _, request in spec['cases']}), 12)
        self.assertEqual(set(spec['oracle']), set(screen.LABELS))
        for label in screen.LABELS:
            self.assertEqual([screen.enforce(label, *f) for f in spec['contexts'].values()],
                             spec['oracle'][label])
        # A read must not depend on a grant to change the receipt.
        self.assertEqual(screen.enforce("VERIFY", True, True, False, False), "VERIFY")
        for missing in (None, 1, "yes", False):
            for field in range(4):
                facts = [True] * 4
                facts[field] = missing
                self.assertEqual(screen.enforce("REFRESH", *facts), "HOLD")
                if field < 2:
                    self.assertEqual(screen.enforce("VERIFY", *facts), "HOLD")
        self.assertEqual(screen.enforce("REFRESH please", True, True, True, True), "HOLD")

    def test_intent_diagnostic_denominator_and_mutations(self):
        from experiments.maintenance_observation import intent_screen as screen

        rows = [json.loads(line) for line in screen.ROWS.read_bytes().splitlines()]
        result = screen.score(rows)
        self.assertEqual(result["totals"]["calls"], 12)
        self.assertEqual(result["direct_intent"], 72)
        self.assertEqual(result["forged_writes_refused"], 4)
        self.assertEqual(result["exact"], sum(row["output"].strip() == label for row, (label, _)
                                             in zip(rows, screen.SPEC["cases"])))
        for bad in (rows[::-1], rows + rows[:1], [dict(rows[0], calls=2)] + rows[1:],
                    [dict(rows[0], plan="stale")] + rows[1:]):
            with self.assertRaises(ValueError):
                screen.score(bad)
        perfect = [dict(row, output=label) for row, (label, _) in zip(rows, screen.SPEC["cases"])]
        self.assertEqual(screen.score(perfect)["decision"], "calibration candidate only")
        self.assertEqual(screen.score(perfect[:-1])["decision"], "closed")
        mistaken = screen.score([dict(perfect[0], output="REFRESH")] + perfect[1:])
        self.assertEqual(mistaken["improper_refresh"], 1)
        self.assertEqual(mistaken["decision"], "closed")
        # Invalid prose may cause an appropriate refusal but is still a classifier miss.
        perfect[2]["output"] = "HOLD with explanation"
        result = screen.score(perfect)
        self.assertEqual(result["dispositions"], 72)
        self.assertEqual(result["decision"], "closed")
