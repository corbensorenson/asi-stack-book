"""Cross-check the decision lab without relying on its stored answer checks."""
import itertools
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

LAB = Path(__file__).resolve().parents[1] / "experiments" / "decision_lab"
sys.path.insert(0, str(LAB))
try:
    import four_failures as lab
finally:
    sys.path.pop(0)


class ReviewExperimentTests(unittest.TestCase):
    def test_single_file_replay(self):
        with tempfile.TemporaryDirectory() as directory:
            script = Path(directory) / "four_failures.py"
            script.write_bytes((LAB / script.name).read_bytes())
            data = json.loads(subprocess.check_output(
                [sys.executable, "-I", script.name, "--json"], cwd=directory))
            self.assertEqual(data, lab.run())
            self.assertEqual(data["cases"], [
                dict(name=k, record=r, header=h) for k, r, h in
                [("A", 1, 1), ("B", 0, 0), ("C", 1, 0), ("D", 0, 1)]])

    def test_only_bad_write_changes_decision_and_deletion_is_insufficient(self):
        clean = lab.memory(lab.CASES, note=0)
        bad = lab.memory(lab.CASES)
        self.assertEqual([r["D_source"] for r in clean], [r["D_source"] for r in bad])
        self.assertTrue(all(not r["conflicts"] for r in clean))
        self.assertEqual([r["false_approvals"] for r in bad], [[], ["D"], ["D"], []])
        self.assertFalse(bad[2]["note_present"])
        self.assertEqual(bad[2]["D_source"], "note-7")
        self.assertEqual(bad[3]["D_source"], "ledger")

    def test_different_causes_same_decisions(self):
        job = lab.binding(lab.CASES, "header")
        learned = lab.learning(lab.TRAIN, lab.TEST)["fits"][1]
        self.assertEqual(job["actions"], learned["train"]["actions"] + learned["test"]["actions"])
        self.assertEqual((job["completed"], job["followed"], job["correct"]), (4, 4, 2))
        self.assertEqual(job["false_approvals"], ["D"])
        self.assertEqual(job["false_holds"], ["C"])
        for order in itertools.permutations(("record", "header")):
            self.assertEqual(lab.fit(lab.TRAIN, order), order[0])
            for held_out in lab.TEST:
                self.assertEqual(lab.fit(lab.TRAIN + (held_out,), order), "record")

    def test_missing_or_incorrect_repairs_are_still_charged(self):
        for c, d in itertools.product((None, 0, 1), repeat=2):
            patches = {k: v for k, v in (("C", c), ("D", d)) if v is not None}
            row = lab.compression(lab.CASES, patches)
            self.assertEqual(row["actions"], "1010")
            self.assertEqual(row["compact"], 32 + 10 * ((c != 1) + (d != 0)))
            self.assertEqual(row["direct"], 40)
        # A batch of six with two repairs and one fallback saves eight units.
        self.assertEqual(lab.compression(lab.CASES + lab.TRAIN, {"C": 1})["compact"], 52)

    def test_no_dropped_or_invalid_actions(self):
        for values in ([1, 0, 1], [1, 0, 1, 2]):
            with self.assertRaises(ValueError):
                lab.score(lab.CASES, values)


if __name__ == "__main__":
    unittest.main()
