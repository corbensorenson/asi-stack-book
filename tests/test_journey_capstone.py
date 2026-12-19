import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.journey_capstone import compare


class JourneyComparison(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((compare.ROOT / "run.json").read_bytes())

    def test_partition_and_score(self):
        _, groups = compare.design()
        self.assertEqual([135, 27, 27], list(map(len, groups.values())))
        self.assertEqual(189, len(set().union(*groups.values())))
        results = compare.check(self.data)
        for method, correct, late in (("arithmetic", 27, 0), ("full", 8, 55), ("tickets", 8, 54)):
            counts = results[method]
            self.assertEqual((27, correct, correct, 0, late),
                             tuple(counts[k] for k in ("parsed", "correct", "useful", "late", "late_calls")))

    def test_repeat_checks_answers_independently_of_timing(self):
        repeat = json.loads((compare.ROOT / "repeat.json").read_bytes())
        scores = compare.check(repeat)
        self.assertEqual(self.data["weights"], repeat["weights"])
        self.assertEqual([0, 1, 1], [scores[k]["late"] for k in ("arithmetic", "full", "tickets")])
        for before, after in zip(self.data["requests"], repeat["requests"], strict=True):
            self.assertEqual(before["journey"], after["journey"])
            for key, arm in before["arms"].items():
                self.assertEqual(arm["answer"], after["arms"][key]["answer"])

    def test_reject_corruption(self):
        for field, break_record in (
            ("case", lambda d: d["requests"].pop()),
            ("answer", lambda d: d["requests"][0]["arms"]["arithmetic"].update(answer="@3")),
            ("clock", lambda d: d["requests"][0]["arms"]["full"]["ns"].pop()),
            ("total", lambda d: d["scores"]["tickets"].update(correct=27)),
            ("plan", lambda d: d.update(plan="unrecognized")),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.setUp()
                break_record(self.data)
                compare.check(self.data)

    def test_deadline_is_inclusive(self):
        arm = self.data["requests"][0]["arms"]["arithmetic"]
        arm["ns"] = [50000] * 31
        self.assertEqual(27, compare.score(self.data)["arithmetic"]["useful"])
        arm["ns"][:16] = [50001] * 16
        self.assertEqual(26, compare.score(self.data)["arithmetic"]["useful"])
