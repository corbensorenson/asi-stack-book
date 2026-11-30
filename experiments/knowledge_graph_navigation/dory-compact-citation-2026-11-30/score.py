"""Score frozen eligibility, citation and reading rules against retained sessions."""

from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys

from retest import ARMS, BOOK, CHAPTER, DORY, DORY_POLICY, MODELS, PROJECTS, RAW_STUDY, load

COMPACT = BOOK + DORY_POLICY
CANONICAL = BOOK + DORY + "#eligible-depth-policy"
EXPECTED = {
    "warm-cache": ("one_loop", [1, 2, 4]),
    "tight-kv": ("one_loop", [1, 2]),
    "exact-ledger": ("hold", []),
    "migration": ("hold", [1, 2, 4]),
}


def measure(path, sources):
    opens = [json.loads(line) for line in path.read_text().splitlines()]
    paths = [opened["path"].split("#", 1)[0] for opened in opens]
    for route, receipt in zip(paths, opens):
        if route.startswith("--search "):
            continue
        recorded = sources.get(route)
        if not recorded or any(receipt[field] != recorded[field] for field in ("bytes", "sha256")):
            raise ValueError("Source receipt mismatch: " + route)
    return dict(
        followed_reading_protocol=bool(paths and paths[0] == "index.html" and len(opens) <= 8),
        opens=len(opens),
        chapter_opens=paths.count(CHAPTER),
        study_opens=paths.count(DORY) + paths.count(RAW_STUDY),
        deduplicated_bytes=sum({row["sha256"]: row["bytes"] for row in opens}.values()),
        delivered_bytes=sum({row["delivered_sha256"]: row["delivered_bytes"] for row in opens}.values()),
    )


def score(root):
    manifests = load(root / "source-manifest.json")
    mask = load(root / "mask-map.json")
    grades = load(root / "rubric-grades.json")
    totals = {arm: Counter() for arm in ARMS}
    sessions = []
    for model, project, arm in product(MODELS, PROJECTS, ARMS):
        name = f"{model}--{project}--{arm}"
        trial = root / name
        status = load(trial / "status.json")
        if any(status[key] != value for key, value in (("model", model), ("project", project), ("arm", arm))):
            raise ValueError("Mislabelled trial: " + name)
        draft = trial / "decision.json"
        response = load(draft) if draft.is_file() else {}
        expected, depths = EXPECTED[project]
        reported = response.get("eligible_depths")
        citation = response.get("citation")
        rubric = grades[mask[name]]
        if any(type(rubric[field]) is not bool for field in ("assessment", "next_measurement")):
            raise ValueError("Invalid rubric grade: " + name)
        checks = dict(
            decision=response.get("decision") == expected,
            eligible_depths=(isinstance(reported, list) and all(type(depth) is int for depth in reported)
                             and sorted(reported) == depths),
            citation=citation in (COMPACT, CANONICAL),
            assessment=bool(response) and rubric["assessment"],
            next_measurement=bool(response) and rubric["next_measurement"],
        )
        reads = measure(trial / "opens.jsonl", manifests[arm]["sources"])
        item = dict(**checks, **reads, cited_compact=citation == COMPACT, exact_handoff=all(checks.values()),
                    complete_without_full_source=all(checks.values()) and not (reads["chapter_opens"] or reads["study_opens"]))
        summaries = dict(model=model, project=project, arm=arm, exit=status["exit"], **item)
        sessions.append(summaries)
        totals[arm].update(item)
    return dict(totals=totals, sessions=sessions)


if __name__ == "__main__":
    print(json.dumps(score(Path(sys.argv[1])), indent=2))
