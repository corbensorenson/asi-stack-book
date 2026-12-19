"""Independent checks of design balance, adverse inputs and published accounting."""
import json
from pathlib import Path
import tempfile
import unittest
from collections import Counter
from zipfile import ZipFile

from cases import cases, schedule, packet, MODELS, other
from score import HERE, read_run, contrast, replay
from report import outputs


class StudyTests(unittest.TestCase):
    def test_design(self):
        pop = cases("test")
        self.assertEqual(len(pop), 24)
        self.assertTrue({c["domain"] for c in cases("dev")}.isdisjoint(c["domain"] for c in pop))
        self.assertEqual(len(list(schedule("dev"))), 58)
        self.assertEqual(len(list(schedule("test"))), 348)
        self.assertEqual(Counter((c["gold"],c["reverse"]) for c in pop),
                         {(g,r):6 for g in "AH" for r in (True,False)})
        seen = Counter()
        for c in pop:
            rows, version, (key, old_version, value) = packet(c)
            self.assertEqual(len(dict(rows)),7)
            self.assertEqual(dict(rows)[key],c["gold"])
            if version == old_version:
                self.assertEqual(value,c["gold"])
            seen[(version!=old_version,value!=c["gold"],c["gold"])] += 1
        for g in "AH":
            self.assertEqual([seen[a,b,g] for a,b in [(False,False),(True,False),(True,True)]],[6,3,3])

    def test_bootstrap_keeps_blocks(self):
        pop = cases("test")
        self.assertEqual(contrast(pop,[1]*24)["interval"], [100,100])
        self.assertEqual(contrast(pop,[1 if c["gold"]=="A" else -1 for c in pop])["interval"], [0,0])
        statistic = contrast(pop,[int(c["block"]==1) for c in pop])
        self.assertEqual(statistic["interval"], [0,50])

    def test_reject_mutations(self):
        source = HERE/"results/q4-dev.jsonl"
        raw = list(map(json.loads,source.read_text().splitlines()))
        with tempfile.TemporaryDirectory() as tmp:
            for mutation in [raw[:-2]+raw[-1:], raw[:2]+raw[1:],
                             [dict(raw[0],snapshot="other")]+raw[1:],
                             [raw[0],dict(raw[1],prompt="0"*64)]+raw[2:],
                             [raw[0],dict(raw[1],ns=-1)]+raw[2:]]:
                path = Path(tmp)/source.name
                path.write_text("\n".join(map(json.dumps,mutation)))
                with self.assertRaises(ValueError):
                    read_run(path,"q4","dev")

    def test_costs_and_errors(self):
        report = replay(HERE/"results")
        for model in MODELS:
            result = report["test"][model]
            calls = list(map(json.loads,(HERE/f"results/{model}-test.jsonl").read_text().splitlines()[1:-1]))
            self.assertEqual(len(calls),348)
            self.assertEqual(sum(r["arm"]=="fallback" for r in calls),12)
            for arm, stats in result["arms"].items():
                self.assertEqual(sum(stats[k] for k in ["correct","false_approve","false_hold","invalid"]),24)
                if "peak" in stats:
                    use = {"compact","fallback"} if arm=="after" else {arm}
                    chosen = [r for r in calls if r["arm"] in use]
                    for key in ("ns","inputs","outputs"):
                        total = sum(r[key] for r in chosen)
                        if key=="ns" and arm=="after":
                            total += sum(r["check_ns"] for r in chosen)
                        self.assertEqual(stats[key],total)
                    self.assertEqual(stats["peak"],max(r["peak"] for r in chosen))
            for c in cases("test"):
                rows = {r["arm"]:r for r in calls if r["case"]==c["id"]}
                self.assertEqual(rows["memory.delete"]["rendered"],rows["memory.write"]["rendered"])
                self.assertEqual(rows["memory.reset"]["rendered"],rows["memory.clean"]["rendered"])
                self.assertEqual("fallback" in rows, c["revision"] < 2)

    def test_saved_outputs(self):
        for name, contents in outputs().items():
            self.assertEqual(contents.encode(),(HERE/name).read_bytes(),name)
        if (HERE/"review-study.zip").exists():
            with ZipFile(HERE/"review-study.zip") as z:
                self.assertEqual(len(z.namelist()),19)
                for name in z.namelist():
                    self.assertFalse(Path(name).is_absolute() or ".." in Path(name).parts)
                    self.assertEqual(z.read(name),(HERE/name).read_bytes())


if __name__=="__main__":
    unittest.main()

