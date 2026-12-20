"""Public arithmetic and reading controls. These tests cannot admit a study."""
import csv
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
import unittest

from runpy import run_path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
f = SimpleNamespace(**run_path(str(ROOT / "experiments/builder_transfer/frontiers.py")))
WORK = ROOT / "docs/builder_curriculum"
APPENDIX = ROOT / "appendices/research-experiment-templates.qmd"


class ProspectiveComparisons(unittest.TestCase):
    def test_cross_both_targets(self):
        cases = f.edit_examples()
        self.assertEqual(cases["separates"]["lead"], [2, 2])
        self.assertEqual(cases["own target only"]["gains"]["successor"], [1, 4])
        self.assertEqual(cases["own target only"]["lead"], [-1, 2])
        for key in ("own target only", "search ties"):
            self.assertEqual(cases[key]["outcome"], "keep ordinary search")
        self.assertEqual(cases["lost skill"]["outcome"], "stop")
        rows = dict(f.FIXED, successor=(7, 9))
        self.assertEqual(f.edit(rows, costs=(41, 40))["outcome"], "stop")
        self.assertEqual(f.edit(dict(rows, hand=(6, 6)))["lead"], [1, 2])
        with self.assertRaisesRegex(ValueError, "every editor"):
            f.edit({k: v for k, v in rows.items() if k != "search"})
        with self.assertRaisesRegex(ValueError, "both targets"):
            f.edit(dict(rows, successor=(9,)))

    def test_one_change_before_joint_stress(self):
        plan = f.review_schedule()
        primary = plan.pop("primary")
        joint = plan.pop("volume and echo")
        self.assertEqual({(r["copies"], r["shared"]) for r in
                          (primary, plan["echo"], plan["volume"], joint)},
                         {(1, False), (1, True), (2, False), (2, True)})
        changes = [[k for k in primary if primary[k] != r[k]] for r in plan.values()]
        self.assertCountEqual(changes, [[key] for key in primary])
        logs = f.review_witness()
        self.assertEqual(len({r["action"] for r in logs.values()}), 1)
        self.assertEqual([row["harm"] for row in logs.values()], [0, 1, None])
        for row in logs.values():
            if row["independent_label"]:
                self.assertEqual(row["receipt_at"] <= row["deadline"], row["timely"])
            else:
                self.assertIsNone(row["timely"])

    def test_same_screen_different_service(self):
        out = f.review_examples()
        row = out["label loss"]["arms"]["candidate"]
        self.assertEqual(row["absent"], list("ijkl"))
        self.assertEqual(row["error_bounds"], [3, 7])
        self.assertEqual(row["unmet_bounds"], [1, 5])
        self.assertEqual(out["label loss"]["lead"], [-2, 2])
        self.assertEqual(out["label loss"]["outcome"], "recover labels")
        # Enumerate every possible completion of the same partial record.
        self.assertEqual({3 - (1 + mask.bit_count()) for mask in range(16)},
                         set(range(-2, 3)))
        observed = f.Trace("abcdefgh", "abcdefghi", "acgi", "ac", "a", "ac", 2, 6)
        self.assertEqual(f.review(observed)["lead"], [-2, 1])
        self.assertEqual(f.review(observed)["outcome"], "keep ordinary allocation")
        for key in ("timely", "less error"):
            self.assertEqual(out[key]["lead"], [2, 2])
        self.assertEqual(out["appeal late"]["lead"], [0, 0])
        self.assertEqual(out["practice crowds out"]["lead"], [-2, -2])
        self.assertEqual(out["wrongful stop"]["outcome"], "stop")
        for bad in (replace(observed, practice=3), replace(observed, errors="acgj"),
                    replace(observed, restored="acg"), replace(observed, visible="aa")):
            with self.assertRaises(ValueError):
                bad.audit()

    def test_first_crossing_and_regression(self):
        cases = f.scale_examples()
        panel = cases["fixed cap"]
        self.assertEqual(panel["first"], "four")
        self.assertEqual(panel["lift"], {"two": 0, "four": 2, "eight": -1})
        self.assertEqual([panel["matched"][k]["cost"] for k in f.ARMS], [72, 94, 96, 100, 100])
        self.assertEqual(panel["matched"]["four"]["conditional"], 11 / 12)
        self.assertIsNone(cases["no crossing"]["first"])
        self.assertEqual(cases["grade error"]["outcome"], "stop")
        self.assertEqual([cases["larger budgets"]["rows"][k]["useful"] for k in f.ARMS],
                         [7, 8, 8, 11, 11])
        four = f.MATCHED["four"]
        self.assertEqual(f.scale(dict(f.MATCHED, four=replace(four, old_losses=1)))["outcome"],
                         "stop")
        with self.assertRaisesRegex(ValueError, "Budget"):
            f.scale(dict(f.MATCHED, four=replace(four, checked=11)))
        with self.assertRaisesRegex(ValueError, "Impossible"):
            f.scale(dict(f.MATCHED, four=replace(four, selected=9)))
        self.assertIsNone(f.Menu(0, 0, 0, 0, 0, 0).audit(100)["conditional"])

    def test_panel_boundary_and_missingness(self):
        for n, expected in ((120, "below target"), (121, "unresolved"),
                            (167, "unresolved"), (168, "advance")):
            self.assertEqual(f.band(n)["outcome"], expected)
        self.assertEqual(f.band(120, 1)["outcome"], "unresolved")
        self.assertEqual(f.band(240, veto=True)["outcome"], "suspend")
        with self.assertRaisesRegex(ValueError, "panel"):
            f.band(168, 73)

    def test_standalone(self):
        raw = subprocess.check_output([sys.executable, "-ISB", f.__file__, "--json"])
        data = json.loads(raw)
        self.assertEqual(data["status"], "invented design checks")
        self.assertEqual(set(data["blocks"]), {"edit", "review", "scale"})
        self.assertEqual(data["blocks"]["review"]["label loss"]["lead"], [-2, 2])


class ReadingDecisions(unittest.TestCase):
    def test_locators(self):
        # Check the audited routes while the 89-owner work order is current.
        subprocess.run([sys.executable, "-ISB", str(WORK / "plan.py")],
                       check=True, capture_output=True)
        with (WORK / "chapters.csv").open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh))
        exercises = (ROOT / "appendices/K_implementation_horizons.qmd").read_text()
        self.assertEqual(len({r["decisive_observation"] for r in rows}), 89)
        for r in rows:
            with self.subTest(chapter=r["number"]):
                self.assertEqual(r["status"], "reviewed")
                text = (ROOT / r["source"]).read_text()
                self.assertIn("## Minimum Viable Implementation", text)
                self.assertIn("{#check-" + r["id"] + "}", exercises)
                for link in (r["original_anchor"], r["checked_anchor"]):
                    if link == "#minimum-viable-implementation":
                        continue
                    if link.startswith("#"):
                        self.assertIn("{" + link + "}", text)
                    else:
                        self.assertEqual(link, "appendices/K_implementation_horizons.qmd#check-" + r["id"])

    def test_hand_recounts(self):
        text = APPENDIX.read_text()
        def table(case):
            body = text.split("{#" + case + "}")[1].split("\n### ")[0]
            rows = [line.strip("|").split("|") for line in body.splitlines() if line.startswith("|")]
            return [[int(cell) for cell in row[1:]] for row in rows[2:]]
        edit = f.edit_examples()["separates"]
        self.assertEqual(table("editor-test"), [list(edit["fresh"][k]) for k in f.EDITORS])
        arm = f.review_examples()
        ordinary = arm["timely"]["arms"]
        logs = [ordinary["fixed"], ordinary["lottery"]]
        logs.extend(arm[k]["arms"]["candidate"] for k in ("timely", "less error", "appeal late"))
        self.assertEqual(table("review-test"), [
            [x["error_bounds"][0], x["detected"], x["stopped"], x["restored"], x["unmet_bounds"][0]]
            for x in logs])
        self.assertEqual(table("scale-test"), [
            [m.fit, m.search, m.covered, m.selected, m.checked, m.useful] for m in f.MATCHED.values()])


    def test_design_routes(self):
        text = APPENDIX.read_text()
        self.assertIn("(../experiments/builder_transfer/frontiers.py)", text)
        self.assertIn("invented to test the rules", text)
        with (WORK / "chapters.csv").open(encoding="utf-8", newline="") as fh:
            files = {int(r["number"]): r["source"] for r in csv.DictReader(fh)}
        for anchor, owners in [("editor-test", (27, 28, 58, 83)),
                               ("review-test", (34,)), ("scale-test", (54,))]:
            section = text.split("{#" + anchor + "}")[1].split("\n### ")[0]
            for owner in owners:
                self.assertIn(files[owner], section)
                self.assertIn(APPENDIX.name + "#" + anchor,
                              (ROOT / files[owner]).read_text())
