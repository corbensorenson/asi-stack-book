#!/usr/bin/env python3
"""Audit project-mining scores and the previously opened serving chapters."""
import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
from urllib.parse import urlsplit

RUN = Path(__file__).resolve().parent
TARGETS = {
    "fast_generation": "chapters/fast-generation-architectures.html",
    "substrates": "chapters/replaceable-cognitive-substrates-beyond-transformer-monoculture.html",
}
spec = spec_from_file_location("project_mining_score", RUN.parent / "project-mining-2026-11-29" / "score.py")
mining = module_from_spec(spec)
spec.loader.exec_module(mining)


def page_charges(reads, target):
    opened = [row for row in reads if "sha256" in row
              and urlsplit(row["canonical_route"]).path == target]
    return dict(opens=len(opened), deduplicated_bytes=sum({r["sha256"]: r["bytes"] for r in opened}.values()))


def score(suite, results, archives):
    output = mining.score(suite, results, archives)
    panels = mining.load(suite)["panels"]
    cohorts = mining.load(RUN / "cohorts.json")
    expected = sorted(key for panel in panels.values() for key in panel["ids"])
    if sorted(key for group in cohorts.values() for key in group) != expected:
        raise ValueError("The frozen cohorts must cover each brief exactly once")
    for arm in archives:
        marks = {}
        targeted = {name: dict(opens=0, deduplicated_bytes=0) for name in TARGETS}
        for panel in panels:
            prefix = f"{panel}-{arm}"
            marks.update(mining.load(results / f"{prefix}-grades.json")["questions"])
            reads = mining.load(results / f"{prefix}-opens.json")["reads"]
            for name, path in TARGETS.items():
                charges = page_charges(reads, path)
                for key, value in charges.items():
                    targeted[name][key] += value
        output["totals"][arm]["target_pages"] = targeted
        output["totals"][arm]["cohorts"] = {
            name: dict(briefs=len(keys), **{field: sum(marks[key][field] for key in keys) for field in mining.CRITERIA})
            for name, keys in cohorts.items()
        }
    return output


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
