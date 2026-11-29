#!/usr/bin/env python3
"""Compare paired release-observer traces. Run: python3 analysis.py TRACE.jsonl

Adapted from the study's release-trace.py.

Exact citation for this analysis policy and first test
https://corbensorenson.github.io/asi-stack-book/products/evidence-registry/study-matched-release.html#compare-your-release-trace

Pair the same bursts and caller IDs under matched authority, observations, deadlines and
freshness. Score every attempt, including holds. Compare accepted SHA-256 digests with
the independently recorded commit at decision time. Charge all HTTP requests and bytes
on both hops, including start lines, headers and bodies. Use null for an unmeasured
total. Recover authoritative commit history before grading a trace that lacks expected
digests.

Apply the gates separately in each workload stratum. Both arms need zero false closures,
and the candidate must verify at least as many callers in every paired burst. Neither
HTTP work total can rise and at least one must fall. All-attempt nearest-rank p95 from
scheduled arrival must be at most 3 ms above the rival. Keep placement unresolved if a
gate fails or total work is unknown.

Before tuning or opening outcomes, reserve untouched release lineages and freeze
separate strata for caller overlap, direct cache sharing and revision timing. On those
held-out bursts, compare the gateway with direct single-flight checking and a shared
bounded cache wherever feasible. Run in shadow and hold rollout if the expected digest
cannot be established or a stale digest is accepted. Recover missing inner-hop telemetry
before comparing work. Check all gates in each prespecified stratum before reporting
pooled totals, including paired verified outcomes and queue-inclusive p95. Deploy only
within an eligible stratum.

The public crossover used eight repeated synthetic lineages and separately addressed
HTTP processes on one host. A new trace supports only its own comparisons. The published
3 ms allowance is a study choice. Freeze and report any different deployment margin.

Input: one JSON Lines object per arm and burst. Fields: pair, stratum, lineage, arm, requests, http_bytes, calls. Each call has id, expected_digest, observed_digest (null on a hold), decision_ms. Use one direct and one gateway row per pair.

"""

import argparse
import json
from collections import defaultdict
from fractions import Fraction
from math import isfinite
from pathlib import Path


ARMS = ("direct", "gateway")
WORK = ("requests", "http_bytes")
LATENCY_MARGIN_MS = 3


def measured_sum(values):
    return sum(values) if all(value is not None for value in values) else None


def p95(values):
    rank = (95 * len(values) + 99) // 100
    return sorted(values)[rank - 1]


def nonnegative(value, field, integer=False):
    valid_type = type(value) is int if integer else type(value) in (int, float)
    if not valid_type or (type(value) is float and not isfinite(value)) or value < 0:
        raise ValueError(f"{field} must be a finite nonnegative number")
    return value


def summarize(rows):
    calls = [call for row in rows for call in row["calls"]]
    held = sum(call["observed_digest"] is None for call in calls)
    verified = sum(call["observed_digest"] == call["expected_digest"] for call in calls)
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
        unknown = [f"{arm}.{metric}" for arm in ARMS for metric in WORK if arms[arm][metric] is None]
        closure_equal = all(
            summarize([pair["direct"]])["verified"] == summarize([pair["gateway"]])["verified"]
            for pair in matches
        )
        decision = "unresolved"
        if not unknown and all(summary["false_closures"] == 0 for summary in arms.values()):
            for arm, rival in (ARMS, ARMS[::-1]):
                candidate, baseline = arms[arm], arms[rival]
                # Compare decimal millisecond values at the inclusive margin.
                p95_delta = Fraction(str(candidate["p95_ms"])) - Fraction(str(baseline["p95_ms"]))
                if (
                    all(
                        summarize([pair[arm]])["verified"] >= summarize([pair[rival]])["verified"]
                        for pair in matches
                    )
                    and all(candidate[m] <= baseline[m] for m in WORK)
                    and any(candidate[m] < baseline[m] for m in WORK)
                    and p95_delta <= LATENCY_MARGIN_MS
                ):
                    decision = arm
        results[stratum] = {
            "pairs": len(matches),
            "lineages": len({pair["direct"]["lineage"] for pair in matches}),
            "arms": arms,
            "paired_verified_counts_equal": closure_equal,
            "unknown_work": unknown,
            "decision": decision,
        }
    if not results:
        raise ValueError("no paired traces")
    return {"latency_margin_ms": LATENCY_MARGIN_MS, "strata": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("trace", type=Path)
    args = parser.parse_args()
    try:
        with args.trace.open() as stream:
            rows = [json.loads(line) for line in stream if line.strip()]
        print(json.dumps(compare(rows), indent=2))
    except (KeyError, TypeError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
