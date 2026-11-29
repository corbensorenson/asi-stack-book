"""Verify source receipts and apply frozen mechanical and masked rubric scores."""

from collections import Counter
import itertools
import json
from pathlib import Path
import sys
from run import ADDED, ARMS, BOOK, COHORT, COMMON, MODELS, REG

POLICY = BOOK + REG + "study-matched-release.html#compare-your-release-trace"
SCIFACT = BOOK + REG + "study-citation-retrieval.html#"
EXPECTED = {
    "calibration": ("gateway", {POLICY}),
    "museum": ("hold", {POLICY}),
    "transit": ("hold", {POLICY}),
    "scholar": ("keep_single", {SCIFACT+"run-three-paper-selection", SCIFACT+"citation-certification-failures"}),
}


def load(path):
    return json.loads(path.read_text())


def score(root):
    receipts = load(root/"source-manifest.json")["sources"]
    grades = load(root/"rubric-grades.json")
    mask = load(root/"mask-map.json")
    results = []
    totals = {arm: Counter() for arm in ARMS}
    for model, project, arm in itertools.product(MODELS, COHORT, ARMS):
        name = f"{model}--{project}--{arm}"
        trial = root/name
        status = load(trial/"status.json")
        submitted = (trial/"decision.json").is_file()
        response = load(trial/"decision.json") if submitted else {}
        grade = grades[mask[name]]
        if any(type(grade[k]) is not bool for k in ("assessment", "next_measurement")):
            raise ValueError(f"invalid grade {name}")
        expected, citations = EXPECTED[project]
        checks = dict(decision=response.get("decision") == expected,
                      citation=response.get("citation") in citations,
                      assessment=submitted and grade["assessment"],
                      next_measurement=submitted and grade["next_measurement"])
        opens = [json.loads(line) for line in (trial/"opens.jsonl").read_text().splitlines()]
        if len(opens) > 8 or (submitted and (not opens or opens[0]["path"] != "index.html")):
            raise ValueError(f"opening protocol violation in {name}")
        admitted = COMMON | (ADDED if arm == "project_mining" else {})
        for opened in opens:
            path = opened["path"].split("#", 1)[0]
            if path.startswith("--search "):
                continue
            if path not in admitted or any(opened[k] != receipts[path][k] for k in ("bytes", "sha256")):
                raise ValueError(f"source receipt does not match retained input in {name}: {path}")
        payloads = {r["sha256"]:r["bytes"] for r in opens}
        entry = dict(model=model, project=project, arm=arm, exit=status["exit"], **checks,
                     exact_handoff=all(checks.values()), opens=len(opens),
                     deduplicated_bytes=sum(payloads.values()))
        totals[arm].update({k:v for k,v in entry.items() if isinstance(v,int) and k != "exit"})
        results.append(entry)
    return dict(totals=totals, sessions=results)


if __name__ == "__main__":
    print(json.dumps(score(Path(sys.argv[1])), indent=2))
