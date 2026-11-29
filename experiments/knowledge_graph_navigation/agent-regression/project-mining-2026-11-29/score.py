#!/usr/bin/env python3
"""Audit the recorded reads and score the masked project-brief judgments."""
import argparse
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from regression import audit_log, file_digest, load, run_spec

CRITERIA = ("fit", "exclusion", "citation", "first_test")
FLAGS = ("unsupported_numbers", "unsupported_recommendations")


def grades(answer, grade_file, panel):
    grade = load(grade_file)
    answers = grade["questions"]
    if grade["answer_sha256"] != file_digest(answer) or set(answers) != set(panel["ids"]):
        raise ValueError(f"Judgment differs from frozen brief IDs or answer bytes: {answer.name}")
    for key, row in answers.items():
        if any(type(row[field]) is not bool for field in CRITERIA) or (
                not all(row[field] for field in CRITERIA) and not row.get("note")):
            raise ValueError(f"Missing criterion or reason for failed criterion: {answer.name} {key}")
    if any(type(grade[field]) is not int or grade[field] < 0 for field in FLAGS):
        raise ValueError(f"Invalid unsupported assertion count: {answer.name}")
    criteria = {field: sum(row[field] for row in answers.values()) for field in CRITERIA}
    return dict(**criteria, quality=sum(criteria.values()), available=len(answers)*len(CRITERIA),
                **{field: grade[field] for field in FLAGS})


def score(suite, results, archives):
    spec = run_spec(suite)
    for arm, archive in archives.items():
        if file_digest(archive) != spec["editions"][arm]["archive_sha256"]:
            raise ValueError(f"Archive differs from the frozen edition: {arm}")
    panels = {}
    for panel, brief in spec["panels"].items():
        panels[panel] = {}
        for arm, archive in archives.items():
            prefix = f"{panel}-{arm}"
            journal = load(results / f"{prefix}-opens.json")
            if (journal["arm"], journal["panel"]) != (arm, panel):
                raise ValueError(f"Journal differs from its assigned session: {prefix}")
            readings = audit_log(archive, spec, journal)
            paths = [urlsplit(row.get("canonical_route", row["route"])).path for row in journal["reads"]]
            panels[panel][arm] = dict(**readings,
                                     project_index_opens=paths.count("agent/project-mining.json"),
                                     finding_opens=sum(path.startswith("agent/findings/") for path in paths),
                                     full_study_opens=sum(path.startswith("products/evidence-registry/study-")
                                                          and path.endswith(".html") for path in paths),
                                     bulk_graph_opens=sum(path.endswith("/graph.json.gz") for path in paths),
                                     **grades(results / f"{prefix}-answers.md", results / f"{prefix}-grades.json", brief))
    totals = {arm: {field: sum(pair[arm][field] for pair in panels.values())
                    for field in next(iter(panels.values()))[arm]} for arm in archives}
    return dict(suite_revision=file_digest(suite), panels=panels, totals=totals)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", required=True, type=Path)
    parser.add_argument("--results", required=True, type=Path)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--candidate", required=True, type=Path)
    args = parser.parse_args()
    try:
        result = score(args.suite, args.results, {"baseline": args.baseline, "candidate": args.candidate})
    except (ValueError, OSError, KeyError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(result, indent=2))
