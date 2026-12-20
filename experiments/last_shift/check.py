"""Read a practice directory without modifying it. Regrade before checking exact replay."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cases import ROOT, PLAN, canonical, roster
from judge import validate
from packet import assignments, grade, manifest, visible


def verify(target):
    def read(name):
        return json.loads((target/(name+".json")).read_bytes())
    receipt = read("manifest")
    if receipt.get("version") != PLAN["version"]:
        raise ValueError("Unsupported input version. Use the same kit as the original run.")
    groups = {}
    previous = None
    for line in (target/"events.jsonl").read_text().splitlines():
        record = json.loads(line)
        name, row = record["trial"], record["row"]
        if name != previous and name in groups:
            raise ValueError("Repeated trial")
        if set(record) != {"trial","row"} or row["seq"] != len(groups.setdefault(name,[]))+1:
            raise ValueError("Duplicate, changed or missing event")
        groups[name].append(row)
        previous = name
    inputs = (target/"visible.jsonl").read_text().splitlines()
    if inputs != [canonical(visible(rows)) for rows in groups.values()]:
        raise ValueError("Visible observations do not match")
    reference = roster()
    grades, report = grade(reference, groups)
    for what, actual in [("grades",grades),("summary",report)]:
        if canonical(actual) != canonical(read(what)):
            raise ValueError(f"Independent {what} mismatch")
    actual = manifest(groups, grades, report)
    if receipt != actual:
        raise ValueError("Manifest mismatch")
    if actual != json.loads((ROOT/"expected.json").read_text()):
        raise ValueError("Recomputed record differs from the saved practice key")
    print(f"Verified {len(groups)} traces for {len(reference)} eligible riders across alternatives.")
    print("This is an exact replay of invented cases. No independent service estimate.")


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("Usage: python3 -ISB check.py PRACTICE_DIRECTORY")
    try:
        verify(Path(sys.argv[1]))
    except (KeyError, ValueError, OSError, TypeError, IndexError) as error:
        raise SystemExit(f"Invalid practice packet. Keep it and replay into a new directory. {error}")
