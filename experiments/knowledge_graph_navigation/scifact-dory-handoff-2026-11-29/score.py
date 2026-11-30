"""Score registered handoff criteria and verify deduplicated read receipts."""

from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys

from retest import ARMS, BOOK, MODELS, PROJECTS, PROTOCOL_URL, REG, load

SCI = BOOK + REG + "study-citation-retrieval.html"
SCI_CITATIONS = {SCI + "#run-three-paper-selection", SCI + "#citation-certification-failures", PROTOCOL_URL}
DORY_POLICY = BOOK + REG + "dory-serving-depth.html#eligible-depth-policy"
EXPECTED = {
    "screening": ("keep_single", SCI_CITATIONS),
    "strict-bound": ("keep_single", SCI_CITATIONS),
    "three-depths": ("one_loop", {DORY_POLICY}),
    "burst-depths": ("two_loops", {DORY_POLICY}),
}
FULL_SOURCES = {
    REG + "study-citation-retrieval.html",
    REG + "study-scientific-citation.html",
    REG + "dory-serving-depth.html",
    REG + "dory-serving-depth.json",
    "chapters/fast-generation-architectures.html",
}


def audit_opens(path, sources, submitted):
    opens = [json.loads(line) for line in path.read_text().splitlines()]
    started_at_home = bool(opens) and opens[0]["path"] == "index.html"
    paths = [opened["path"].split("#", 1)[0] for opened in opens]
    for name, receipt in zip(paths, opens):
        if name.startswith("--search "):
            continue
        expected = sources.get(name)
        if not expected or any(receipt[key] != expected[key] for key in ("bytes", "sha256")):
            raise ValueError("Source receipt mismatch: " + name)
    return dict(
        followed_reading_protocol=len(opens) <= 8 and (started_at_home or not submitted),
        opens=len(opens),
        full_source_opens=sum(name in FULL_SOURCES for name in paths),
        deduplicated_bytes=sum({row["sha256"]: row["bytes"] for row in opens}.values()),
        delivered_bytes=sum({row["delivered_sha256"]: row["delivered_bytes"] for row in opens}.values()),
    )


def score(root):
    manifests = load(root / "source-manifest.json")
    mask = load(root / "mask-map.json")
    grades = load(root / "rubric-grades.json")
    sessions = []
    totals = {arm: Counter() for arm in ARMS}
    topics = {topic: {arm: Counter() for arm in ARMS} for topic in ("scifact", "dory")}
    for model, project, arm in product(MODELS, PROJECTS, ARMS):
        name = f"{model}--{project}--{arm}"
        trial = root / name
        status = load(trial / "status.json")
        if any(status[key] != value for key, value in (("model", model), ("project", project), ("arm", arm))):
            raise ValueError("Mislabelled trial: " + name)
        grade = grades[mask[name]]
        if any(type(grade[field]) is not bool for field in ("assessment", "next_measurement")):
            raise ValueError("Invalid rubric score: " + name)
        submitted = (trial / "decision.json").is_file()
        response = load(trial / "decision.json") if submitted else {}
        expected, citations = EXPECTED[project]
        checks = dict(decision=response.get("decision") == expected, citation=response.get("citation") in citations,
                      assessment=submitted and grade["assessment"],
                      next_measurement=submitted and grade["next_measurement"])
        measurements = dict(**checks, exact_handoff=all(checks.values()),
                            **audit_opens(trial / "opens.jsonl", manifests[arm]["sources"], submitted))
        sessions.append(dict(model=model, project=project, arm=arm, exit=status["exit"], **measurements))
        totals[arm].update(measurements)
        topic = "scifact" if citations == SCI_CITATIONS else "dory"
        topics[topic][arm].update(measurements)
    return dict(totals=totals, topics=topics, sessions=sessions)


if __name__ == "__main__":
    print(json.dumps(score(Path(sys.argv[1])), indent=2))
