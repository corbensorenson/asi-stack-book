import argparse
import json
import math
from collections import defaultdict
from dataclasses import dataclass


ARMS = ("direct", "gateway")
WORK_FIELDS = ("requests", "http_bytes")
LATENCY_MARGIN_MS = 3


@dataclass
class Burst:
    caller_ids: set
    verified: int
    false_closures: int
    held: int
    requests: int | None
    http_bytes: int | None
    times: list[float | None]


def read_burst(row):
    caller_ids = set()
    times = []
    verified = false_closures = held = 0

    if not isinstance(row["calls"], list):
        raise ValueError("calls must be an array")
    for call in row["calls"]:
        caller_id = call["id"]
        if caller_id in caller_ids:
            raise ValueError(f"duplicate caller {caller_id!r}")
        caller_ids.add(caller_id)
        if call.get("exit_code", 0) != 0:
            raise ValueError(f"nonzero exit for caller {caller_id!r}")

        expected = call["expected_digest"]
        observed = call.get("observed_digest")
        if not isinstance(expected, str) or (
            observed is not None and not isinstance(observed, str)
        ):
            raise ValueError(f"invalid digest for caller {caller_id!r}")
        if observed is None:
            held += 1
        elif observed == expected:
            verified += 1
        else:
            false_closures += 1

        elapsed = call.get("decision_ms")
        if elapsed is not None and (
            type(elapsed) not in (int, float) or not math.isfinite(elapsed) or elapsed < 0
        ):
            raise ValueError(f"invalid decision latency for caller {caller_id!r}")
        times.append(elapsed)

    for field in WORK_FIELDS:
        value = row.get(field)
        if value is not None and (type(value) is not int or value < 0):
            raise ValueError(f"invalid {field} count")

    return Burst(
        caller_ids, verified, false_closures, held,
        row.get("requests"), row.get("http_bytes"), times,
    )


def read_pairs(trace):
    pairs = defaultdict(dict)
    for line_number, line in enumerate(trace, start=1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            key = (row["stratum"], row["lineage"], row["pair"])
            arm = row["arm"]
            if not isinstance(key[0], str) or arm not in ARMS:
                raise ValueError("invalid stratum or arm")
            if arm in pairs[key]:
                raise ValueError(f"duplicate {arm} burst for {key!r}")
            pairs[key][arm] = read_burst(row)
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"line {line_number}: {error}") from error

    strata = defaultdict(list)
    for key, pair in pairs.items():
        if set(pair) != set(ARMS):
            raise ValueError(f"unmatched burst for {key!r}")
        if pair["direct"].caller_ids != pair["gateway"].caller_ids:
            raise ValueError(f"unmatched callers for {key!r}")
        strata[key[0]].append(pair)
    return strata


def summarize(bursts):
    times = [time for burst in bursts for time in burst.times]
    p95 = None
    if times and None not in times:
        rank = (95 * len(times) + 99) // 100
        p95 = sorted(times)[rank - 1]

    summary = {
        "calls": len(times),
        "verified": sum(burst.verified for burst in bursts),
        "false_closures": sum(burst.false_closures for burst in bursts),
        "held": sum(burst.held for burst in bursts),
        "p95_ms": p95,
    }
    for field in WORK_FIELDS:
        measurements = [getattr(burst, field) for burst in bursts]
        summary[field] = None if None in measurements else sum(measurements)
    return summary


def decide(pairs, arms):
    for summary in arms.values():
        if summary["false_closures"] or any(
            summary[field] is None for field in (*WORK_FIELDS, "p95_ms")
        ):
            return "unresolved"

    for candidate, other in (ARMS, ARMS[::-1]):
        preferred, baseline = arms[candidate], arms[other]
        if (
            all(pair[candidate].verified >= pair[other].verified for pair in pairs)
            and all(preferred[field] <= baseline[field] for field in WORK_FIELDS)
            and any(preferred[field] < baseline[field] for field in WORK_FIELDS)
            and preferred["p95_ms"] <= baseline["p95_ms"] + LATENCY_MARGIN_MS
        ):
            return candidate
    return "unresolved"


def main():
    parser = argparse.ArgumentParser(description="Analyze paired release-status bursts.")
    parser.add_argument("trace", help="path to the JSONL trace")
    args = parser.parse_args()
    try:
        with open(args.trace, encoding="utf-8") as trace:
            strata = read_pairs(trace)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")

    results = {}
    for stratum, pairs in strata.items():
        arms = {arm: summarize([pair[arm] for pair in pairs]) for arm in ARMS}
        results[stratum] = {"decision": decide(pairs, arms), "arms": arms}
    print(json.dumps({"strata": results}, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
