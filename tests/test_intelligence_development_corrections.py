"""Follow the withdrawal correction from a saved citation to each changed comparison."""
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import agent_reading as agent

SPEC = spec_from_file_location("reader", ROOT / "skills/asi-stack-reader/scripts/read_book.py")
reader = module_from_spec(SPEC)
SPEC.loader.exec_module(reader)
LAB = ROOT / "experiments/intelligence_development"
OWNER = "chapters/integrated-reference-architecture"
OLD = "evidence_passage:withdrawal-shared-ranking"
NEW = "evidence_passage:withdrawal-uniform"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def section(path, anchor):
    text = read(path).split("{#" + anchor + "}", 1)[1]
    return " ".join(re.split(r"\n##+ ", text, 1)[0].split())


def related_passages():
    return [r for r in json.loads(read("products/evidence_passages.json"))
            if r["id"].startswith("withdrawal-")]


def citations(passages):
    rows = [dict(r, id="evidence_passage:" + r["id"], section_url="fixture/" + r["id"])
            for r in passages]
    agent.attach_corrections(rows, passages)
    return {r["id"]: r for r in rows}


def affected(report, passages):
    """Derive exact display bindings for the ambiguous quantities in the lesson."""
    settings = {tuple(r["arm"]): r for r in report["settings"]}
    mixed = settings[True, "loss", True, "mixed"]
    chapter = OWNER + ".qmd"
    current = section(chapter, "withdrawal-drill")
    practice = "chapters/reflexive-model-world-systems.qmd"
    earlier = section(practice, "practice-case")
    rows = []
    for name, metric, sign, scale, places, path, anchor, content in [
        ("minus_targeted", "harm", -1, 1, 2, chapter, "withdrawal-drill", current),
        ("minus_lottery", "harm", -1, 1, 3, chapter, "withdrawal-drill", current),
        ("minus_lottery", "restore", -1, 100, 2, chapter, "withdrawal-drill", current),
        ("versus_loss", "restore", 1, 100, 2, chapter, "withdrawal-drill", current),
        ("feedback", "harm", 1, 1, 2, practice, "practice-case", earlier),
        ("erosion", "restore", -1, 100, 2, practice, "practice-case", earlier),
    ]:
        arm = settings[True, "teaching", True, "mixed"] if name == "versus_loss" else mixed
        low, center, high = sorted(v*sign*scale for v in arm["paired"][name][metric])
        value = f"{center:.{places}f}"
        span = f"{low:.2f} to {high:.2f}"
        if not re.search(re.escape(value) + r"[^()]{0,60}\((?:paired range )?" + re.escape(span) + r"\)", content):
            raise ValueError(f"stale contrast {name}/{metric} at {path}#{anchor}")
        rows.append(dict(arm=arm["arm"], contrast=name, metric=metric, multiplier=sign*scale,
                         estimate=value, interval=span, locator=path+"#"+anchor))
    reader_path, = (ROOT / "editions/reader_manuscript/current/chapters").glob("unit-25-*.qmd")
    history = section(chapter, "withdrawal-shared-ranking")
    old_report = json.loads(read(LAB / "oversight.json"))
    old = next(r for r in old_report if r["arm"] == mixed["arm"])
    refs = citations(passages)
    for ref, run, lesson, archive in [(NEW, mixed, current, "oversight_v2.zip"), (OLD, old, history, "oversight.zip")]:
        restored = run["conditional"]["restore"][0]
        if (f"{restored}/384" not in lesson or archive not in lesson or
                f"{restored} of 384" not in refs[ref]["summary"] or not (LAB / archive).is_file()):
            raise ValueError("stale citation " + ref)
        rows.append(dict(agent=ref, locator=refs[ref]["url"], archive=archive,
                         metric="conditional.restore.count", value=restored))
    restored = mixed["conditional"]["restore"][0]
    if f"{restored} of 384" not in read(reader_path) or "oversight_v2.zip" not in read(
            "chapters/open-research-agenda-and-bibliography-plan.qmd"):
        raise ValueError("stale lesson")
    history_lottery = next(r for r in old_report if r["arm"] == [True, "loss", True, "lottery"])
    historical_guard = old["conditional"]["restore"][0] < history_lottery["conditional"]["restore"][0]
    check_lottery = all(row["guarded"] == "lottery" for row in report["primary"].values())
    if not (historical_guard and check_lottery and "Keep the lottery" in current):
        raise ValueError("Reassess the recommendation against the full historical and current policies")
    return dict(source="oversight_v2.json", primary=report["primary"], references=rows,
                reader=str(reader_path.relative_to(ROOT)), decision_changed=False)


class Corrections(unittest.TestCase):
    def test_reverse_map_and_stale_interval(self):
        report = json.loads(read(LAB / "oversight_v2.json"))
        result = affected(report, related_passages())
        self.assertEqual(len(result["references"]), 8)
        for outcome in result["primary"].values():
            self.assertEqual(outcome, {"immediate":"mixed", "guarded":"lottery"})
        mixed = next(r for r in report["settings"] if r["arm"] == [True, "loss", True, "mixed"])
        mixed["paired"]["minus_lottery"]["restore"][0] -= .01
        with self.assertRaisesRegex(ValueError, "stale contrast"):
            affected(report, related_passages())

    def test_historical_and_current_query(self):
        passages = related_passages()
        prior = citations(passages)
        self.assertEqual(prior[OLD]["superseded_by"]["id"], NEW)
        self.assertTrue(prior[OLD]["url"].endswith("#withdrawal-shared-ranking"))
        self.assertTrue(prior[NEW]["url"].endswith("#withdrawal-drill"))
        matches = reader.find_records(agent.lookup_rows(prior.values()), [OLD, "withdrawal drill"])
        self.assertEqual([q["matches"][0]["id"] for q in matches], [OLD, NEW])
        self.assertEqual(matches[0]["matches"][0]["superseded_by"]["id"], NEW)
        current = next(r for r in passages if r["record_version"] == "current")
        current["summary"] = prior[OLD]["summary"]
        with self.assertRaisesRegex(ValueError, "stale citation"):
            affected(json.loads(read(LAB/"oversight_v2.json")), passages)

    def test_missing_successor_cycle_and_unrelated_record(self):
        passages = related_passages()
        current, old = sorted(passages, key=lambda r:r["record_version"])
        with self.assertRaises(ValueError):
            citations([old])
        other = dict(id="other", links=[], summary="unrelated")
        self.assertNotIn("superseded_by", citations([*passages, other])["evidence_passage:other"])
        old["links"].append(dict(predicate="supersedes_decision", target=NEW))
        with self.assertRaises(ValueError):
            citations([current, old])

    def test_snapshot_change(self):
        index = dict(evidence_lookup=dict(catalog="records"), source_commit="x", snapshot_id="a")
        for commit, snapshot in [("y","a"), ("x","b")]:
            catalog = dict(records=[], source_commit=commit, snapshot_id=snapshot)
            with patch.object(reader, "fetch", side_effect=list(map(json.dumps, [index, catalog]))):
                with self.assertRaisesRegex(ValueError, "Publication changed"):
                    reader.find_passages(agent.BOOK, [OLD])


if __name__ == "__main__":
    print(json.dumps(affected(json.loads(read(LAB / "oversight_v2.json")), related_passages()), indent=2))

