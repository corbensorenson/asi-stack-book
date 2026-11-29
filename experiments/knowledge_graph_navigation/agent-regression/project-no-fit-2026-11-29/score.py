#!/usr/bin/env python3
"""Audit project-brief reads and summarize the predefined fit cohorts."""
import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from urllib.parse import urlsplit

RUN = Path(__file__).resolve().parent
NO_FIT_ROUTE = "agent/project-mining/no-fit.json"
spec = spec_from_file_location("project_mining_score", RUN.parent / "project-mining-2026-11-29" / "score.py")
mining = module_from_spec(spec)
spec.loader.exec_module(mining)


def score(suite, results, archives):
    outcome = mining.score(suite, results, archives)
    panels = mining.load(suite)["panels"]
    cohorts = mining.load(RUN / "cohorts.json")
    brief_ids = {key for panel in panels.values() for key in panel["ids"]}
    grouped_ids = [key for group in cohorts.values() for key in group]
    if len(grouped_ids) != len(brief_ids) or set(grouped_ids) != brief_ids:
        raise ValueError("Every brief needs exactly one frozen cohort")
    scorecards = {arm: {} for arm in archives}
    for panel in panels:
        for arm in archives:
            prefix = f"{panel}-{arm}"
            scorecards[arm].update(mining.load(results / f"{prefix}-grades.json")["questions"])
            reads = mining.load(results / f"{prefix}-opens.json")["reads"]
            outcome["panels"][panel][arm]["no_fit_scope_opens"] = sum(
                urlsplit(row.get("canonical_route", row["route"])).path == NO_FIT_ROUTE
                and row.get("displayed_bytes", 0) > 0 for row in reads)
    for arm in archives:
        outcome["totals"][arm]["no_fit_scope_opens"] = sum(
            pair[arm]["no_fit_scope_opens"] for pair in outcome["panels"].values())
    outcome["cohorts"] = {}
    for group, keys in cohorts.items():
        outcome["cohorts"][group] = {}
        for arm, grades in scorecards.items():
            selected = [grades[key] for key in keys]
            counts = {field: sum(row[field] for row in selected) for field in mining.CRITERIA}
            outcome["cohorts"][group][arm] = dict(
                **counts, quality=sum(counts.values()), briefs=len(selected),
                citation_and_test=sum(row["citation"] and row["first_test"] for row in selected))
    return outcome


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("suite", "results", "baseline", "candidate"):
        parser.add_argument("--" + argument, required=True, type=Path)
    args = parser.parse_args()
    try:
        output = score(args.suite, args.results, {"baseline": args.baseline, "candidate": args.candidate})
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(output, indent=2))
