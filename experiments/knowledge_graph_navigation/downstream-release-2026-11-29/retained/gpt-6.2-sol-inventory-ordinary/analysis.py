import argparse
import json
from collections import defaultdict
from dataclasses import dataclass


ARMS = ("direct", "gateway")
WORK_METRICS = ("requests", "http_bytes")
LATENCY_MARGIN_MS = 3


@dataclass
class Burst:
    callers: set[str]
    verified: int
    false_closures: int
    held: int
    requests: int | None
    http_bytes: int | None
    times: list[int | float | None]

    @classmethod
    def from_row(cls, row):
        callers = set()
        verified = false_closures = held = 0
        times = []
        for call in row["calls"]:
            caller = call["id"]
            if caller in callers:
                raise ValueError(f"duplicate caller {caller!r}")
            callers.add(caller)
            expected = call["expected_digest"]
            observed = call["observed_digest"]
            if observed is None:
                held += 1
            elif observed == expected:
                verified += 1
            else:
                false_closures += 1
            times.append(call.get("decision_ms"))

        return cls(callers, verified, false_closures, held,
                   row.get("requests"), row.get("http_bytes"), times)


def load_strata(trace):
    strata = defaultdict(lambda: defaultdict(dict))
    for line_number, line in enumerate(trace, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            pair = strata[row["stratum"]][row["lineage"], row["pair"]]
            arm = row["arm"]
            if arm not in ARMS or arm in pair:
                raise ValueError(f"unexpected or duplicate arm {arm!r}")
            pair[arm] = Burst.from_row(row)
        except (ValueError, KeyError, TypeError) as error:
            raise ValueError(f"line {line_number}: {error}") from error

    for stratum, pairs in strata.items():
        for (lineage, pair_id), pair in pairs.items():
            label = f"stratum {stratum!r}, lineage {lineage!r}, pair {pair_id!r}"
            if len(pair) != len(ARMS):
                raise ValueError(f"unmatched burst in {label}")
            if pair["direct"].callers != pair["gateway"].callers:
                raise ValueError(f"unmatched callers in {label}")
    return strata


def nearest_rank_p95(times):
    if not times or None in times:
        return None
    rank = (95 * len(times) + 99) // 100
    return sorted(times)[rank - 1]


def summarize(bursts):
    summary = {
        "calls": sum(len(burst.callers) for burst in bursts),
        "verified": sum(burst.verified for burst in bursts),
        "false_closures": sum(burst.false_closures for burst in bursts),
        "held": sum(burst.held for burst in bursts),
        "p95_ms": nearest_rank_p95([time for burst in bursts for time in burst.times]),
    }
    for metric in WORK_METRICS:
        values = [getattr(burst, metric) for burst in bursts]
        summary[metric] = None if None in values else sum(values)
    return summary


def placement(arms, pairs):
    for arm in arms.values():
        if arm["false_closures"] or any(
            arm[metric] is None for metric in (*WORK_METRICS, "p95_ms")
        ):
            return "unresolved"

    for candidate, comparator in (ARMS, ARMS[::-1]):
        chosen = arms[candidate]
        other = arms[comparator]
        if (
            all(pair[candidate].verified >= pair[comparator].verified for pair in pairs)
            and all(chosen[metric] <= other[metric] for metric in WORK_METRICS)
            and any(chosen[metric] < other[metric] for metric in WORK_METRICS)
            and chosen["p95_ms"] <= other["p95_ms"] + LATENCY_MARGIN_MS
        ):
            return candidate
    return "unresolved"


def analyze(trace):
    results = {}
    for stratum, bursts in load_strata(trace).items():
        pairs = bursts.values()
        arms = {arm: summarize([pair[arm] for pair in pairs]) for arm in ARMS}
        results[stratum] = {"decision": placement(arms, pairs), "arms": arms}
    return {"strata": results}


def main():
    parser = argparse.ArgumentParser(description="Analyze matched release-status bursts.")
    parser.add_argument("trace", help="path to the JSONL trace")
    args = parser.parse_args()
    try:
        with open(args.trace, encoding="utf-8") as trace:
            result = analyze(trace)
        print(json.dumps(result, allow_nan=False))
    except (OSError, ValueError, TypeError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
