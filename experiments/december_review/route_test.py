"""Compare selectors on saved whole answers. Grades enter the online rule only after delivery."""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path
from values import BASE, HERE, grade, grade_values, log
from labels import labelled
from recount import load

ARMS = ("full", "structured", "hybrid")


def conflicts(case):
    approved = defaultdict(set)
    for key, value, status in case["rows"]:
        if status == "approved" and key in case["query"]:
            approved[key].add(value)
    return any(len(v) > 1 for v in approved.values())


def routes(folder, parser):
    saved = {tuple(r["key"]): r["raw"] for r in load(folder, "g12")[1:]}
    history = defaultdict(Counter)
    for domain, family, _ in BASE:
        key = (domain, family, "fresh")
        case = log(key)
        status = "structured" if conflicts(case) else "full"
        prior = max(ARMS, key=history[domain].__getitem__)
        truth = grade(case)
        hits = {
            a: sum(
                t == v for t, v in zip(truth, parser(case, saved[*key, a]), strict=True)
            )
            for a in ARMS
        }
        yield [
            domain,
            family,
            *hits.values(),
            status,
            hits[status],
            prior,
            hits[prior],
            max(hits.values()),
        ]
        history[domain].update(hits)


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        "parser domain family full structured hybrid conflict score prior score_prior oracle".split()
    )
    for parser in (grade_values, labelled):
        for row in routes(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE, parser):
            writer.writerow([parser.__name__, *row])
