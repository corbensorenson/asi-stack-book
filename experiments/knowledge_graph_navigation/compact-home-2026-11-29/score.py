"""Audit source reads and score the matched homepage retest."""

from collections import Counter
import itertools
import json
from pathlib import Path
import sys
from compare import ARMS, BOOK, MODELS, PROJECTS, REG, SCIFACT_DIAGNOSTICS, TRACE_POLICY, load

POLICY = BOOK + REG + "study-matched-release.html#compare-your-release-trace"
SCI = BOOK + REG + "study-citation-retrieval.html"
EXPECTED = {
    "planetarium": ("direct", {POLICY}),
    "river": ("hold", {POLICY}),
    "library": ("hold", {POLICY}),
    "conservation": ("keep_single", {SCI+"#run-three-paper-selection", SCI+"#citation-certification-failures"}),
}
STUDY_HTML = {REG+name for name in ("study-matched-release.html", "study-citation-retrieval.html")}


def score(root):
    sources = load(root/"source-manifest.json")
    mask = load(root/"mask-map.json")
    grades = load(root/"rubric-grades.json")
    results = []
    totals = {arm: Counter() for arm in ARMS}
    for model, project, arm in itertools.product(MODELS, PROJECTS, ARMS):
        name = f"{model}--{project}--{arm}"
        trial = root/name
        status = load(trial/"status.json")
        submitted = (trial/"decision.json").is_file()
        response = load(trial/"decision.json") if submitted else {}
        grade = grades[mask[name]]
        if any(type(grade[field]) is not bool for field in ("assessment", "next_measurement")):
            raise ValueError(f"Invalid rubric score for {name}")
        expected, citations = EXPECTED[project]
        checks = dict(decision=response.get("decision") == expected,
                      citation=response.get("citation") in citations,
                      assessment=submitted and grade["assessment"],
                      next_measurement=submitted and grade["next_measurement"])
        opens = [json.loads(line) for line in (trial/"opens.jsonl").read_text().splitlines()]
        if len(opens) > 8 or (submitted and (not opens or opens[0]["path"] != "index.html")):
            raise ValueError("Opening protocol violation: " + name)
        paths = []
        for opened in opens:
            path = opened["path"].split("#",1)[0]
            paths.append(path)
            if path.startswith("--search "):
                continue
            frozen = sources[arm]["sources"].get(path)
            if frozen is None or any(opened[key] != frozen[key] for key in ("bytes", "sha256")):
                raise ValueError(f"Source receipt mismatch in {name}: {path}")
        relevant = SCIFACT_DIAGNOSTICS if project == "conservation" else TRACE_POLICY
        candidates = STUDY_HTML | {relevant, REG+"release-trace.py", REG+"scifact-certification-failures.json",
                                  "agent/findings/shared-release-observations.json",
                                  "agent/findings/price-wider-citation-search.json",
                                  "agent/passages/"+REG+"study-citation-retrieval/anchors/run-three-paper-selection.json"}
        first_relevant = next((path for path in paths if path in candidates), None)
        item = dict(model=model, project=project, arm=arm, exit=status["exit"], **checks,
                    exact_handoff=all(checks.values()), opens=len(opens),
                    study_opens=sum(path in STUDY_HTML for path in paths),
                    compact_first=first_relevant == relevant,
                    deduplicated_bytes=sum({row["sha256"]:row["bytes"] for row in opens}.values()),
                    delivered_bytes=sum({row["delivered_sha256"]:row["delivered_bytes"] for row in opens}.values()))
        totals[arm].update({k: v for k, v in item.items() if isinstance(v, int) and k != "exit"})
        results.append(item)
    return dict(totals=totals, sessions=results)


if __name__ == "__main__":
    print(json.dumps(score(Path(sys.argv[1])), indent=2))
