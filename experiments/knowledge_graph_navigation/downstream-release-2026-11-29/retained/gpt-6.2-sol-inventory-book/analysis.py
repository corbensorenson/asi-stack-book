#!/usr/bin/env python3
"""Replay paired release bursts under the Release Observer Crossover Protocol.

Adapted from experiments/matched_publication_boundary/crossover/analyze.py
in the supplied ASI Stack study.
"""

import argparse
import json
from collections import defaultdict
from math import ceil, isfinite
from pathlib import Path


ARMS = ("direct", "gateway")
WORK = ("requests", "http_bytes")
LATENCY_MARGIN_MS = 3


def measured_sum(values):
    return sum(values) if all(value is not None for value in values) else None


def p95(values):
    return sorted(values)[ceil(len(values) * 0.95) - 1]


def nonnegative(value, field, integer=False):
    valid_type = type(value) is int if integer else type(value) in (int, float)
    if not valid_type or value < 0 or (type(value) is float and not isfinite(value)):
        raise ValueError(f"{field} must be a finite nonnegative number")


def verified_count(calls):
    return sum(call["observed_digest"] == call["expected_digest"] for call in calls)


def summarize(rows):
    calls = [call for row in rows for call in row["calls"]]
    held = sum(call["observed_digest"] is None for call in calls)
    verified = verified_count(calls)
    return {
        "calls": len(calls),
        "verified": verified,
        "false_closures": len(calls) - held - verified,
        "held": held,
        **{metric: measured_sum([row.get(metric) for row in rows]) for metric in WORK},
        "p95_ms": p95([call["decision_ms"] for call in calls]),
    }


def compare(rows):
    pairs = defaultdict(dict)
    for row in rows:
        pair = pairs[row["pair"]]
        arm = row["arm"]
        if arm not in ARMS or arm in pair:
            raise ValueError(f"unexpected or repeated arm for {row['pair']}")
        ids = set()
        for call in row["calls"]:
            if call["id"] in ids:
                raise ValueError(f"repeated caller for {row['pair']}")
            ids.add(call["id"])
            for key in ("expected_digest", "observed_digest"):
                digest = call[key]
                if key == "observed_digest" and digest is None:
                    continue
                if not isinstance(digest, str) or len(digest) != 64 or any(
                    char not in "0123456789abcdef" for char in digest
                ):
                    raise ValueError(f"{key} must be a lowercase SHA-256 digest")
            nonnegative(call["decision_ms"], "decision_ms")
        for metric in WORK:
            if row.get(metric) is not None:
                nonnegative(row[metric], metric, integer=True)
        if not ids:
            raise ValueError(f"empty attempt list for {row['pair']}")
        pair[arm] = row

    groups = defaultdict(list)
    for name, pair in pairs.items():
        if set(pair) != set(ARMS):
            raise ValueError(f"missing matched arm for {name}")
        direct, gateway = (pair[arm] for arm in ARMS)
        if direct["stratum"] != gateway["stratum"] or direct["lineage"] != gateway["lineage"]:
            raise ValueError(f"stratum or lineage mismatch for {name}")
        if {call["id"] for call in direct["calls"]} != {call["id"] for call in gateway["calls"]}:
            raise ValueError(f"caller mismatch for {name}")
        groups[direct["stratum"]].append(pair)

    results = {}
    for stratum, matches in sorted(groups.items()):
        arms = {arm: summarize([pair[arm] for pair in matches]) for arm in ARMS}
        work_measured = all(summary[metric] is not None for summary in arms.values() for metric in WORK)
        decision = "unresolved"
        if work_measured and all(summary["false_closures"] == 0 for summary in arms.values()):
            for candidate_arm, rival_arm in (ARMS, ARMS[::-1]):
                candidate, rival = arms[candidate_arm], arms[rival_arm]
                if (
                    all(
                        verified_count(pair[candidate_arm]["calls"]) >= verified_count(pair[rival_arm]["calls"])
                        for pair in matches
                    )
                    and all(candidate[m] <= rival[m] for m in WORK)
                    and any(candidate[m] < rival[m] for m in WORK)
                    and candidate["p95_ms"] - rival["p95_ms"] <= LATENCY_MARGIN_MS
                ):
                    decision = candidate_arm
                    break
        results[stratum] = {
            "arms": arms,
            "decision": decision,
        }
    if not results:
        raise ValueError("no paired traces")
    return {"strata": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    args = parser.parse_args()
    try:
        with args.trace.open(encoding="utf-8") as stream:
            rows = [json.loads(line) for line in stream if line.strip()]
        print(json.dumps(compare(rows), indent=2))
    except (KeyError, OSError, TypeError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
