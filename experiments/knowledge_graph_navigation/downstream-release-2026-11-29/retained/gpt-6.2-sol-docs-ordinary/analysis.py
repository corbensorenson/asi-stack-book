import argparse
import json
import math
from dataclasses import dataclass


ARMS = ("direct", "gateway")
WORK = ("requests", "http_bytes")
LATENCY_MARGIN_MS = 3


@dataclass
class Burst:
    caller_ids: set[str]
    verified: int
    false_closures: int
    held: int
    latencies: list[int | float | None]
    requests: int | None
    http_bytes: int | None


def required_text(record, field):
    value = record[field]
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field} must be a nonempty string")
    return value


def work_count(record, field):
    value = record.get(field)
    if value is not None and (type(value) is not int or value < 0):
        raise ValueError(f"{field} must be a nonnegative integer or null")
    return value


def read_burst(record):
    calls = record["calls"]
    if not isinstance(calls, list):
        raise ValueError("calls must be a list")

    caller_ids = set()
    verified = false_closures = held = 0
    latencies = []
    for call in calls:
        caller_id = required_text(call, "id")
        if caller_id in caller_ids:
            raise ValueError(f"duplicate caller {caller_id!r}")
        caller_ids.add(caller_id)

        for field in ("exit_code", "exit_status", "returncode", "return_code", "exit"):
            if field in call and (type(call[field]) is not int or call[field] != 0):
                raise ValueError(f"caller {caller_id!r} has an unsuccessful exit")

        expected = required_text(call, "expected_digest")
        observed = call["observed_digest"]
        if observed is None:
            held += 1
        elif not isinstance(observed, str) or not observed:
            raise ValueError(f"caller {caller_id!r} has an invalid observation digest")
        elif observed == expected:
            verified += 1
        else:
            false_closures += 1

        latency = call.get("decision_ms")
        if latency is not None and (
            type(latency) not in (int, float) or not math.isfinite(latency) or latency < 0
        ):
            raise ValueError(f"caller {caller_id!r} has an invalid decision latency")
        latencies.append(latency)

    return Burst(
        caller_ids, verified, false_closures, held, latencies,
        work_count(record, "requests"), work_count(record, "http_bytes"),
    )


def read_pairs(trace):
    strata = {}
    for line_number, line in enumerate(trace, 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
            stratum = required_text(record, "stratum")
            pair = required_text(record, "pair")
            lineage = required_text(record, "lineage")
            arm = record["arm"]
            if arm not in ARMS:
                raise ValueError(f"unknown arm {arm!r}")
            arms = strata.setdefault(stratum, {}).setdefault((pair, lineage), {})
            if arm in arms:
                raise ValueError(f"duplicate {arm} burst for {pair!r}, lineage {lineage!r}")
            arms[arm] = read_burst(record)
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"line {line_number}: {error}") from error

    for stratum, pairs in strata.items():
        for (pair, lineage), arms in pairs.items():
            if len(arms) != len(ARMS) or arms["direct"].caller_ids != arms["gateway"].caller_ids:
                raise ValueError(f"unmatched burst in {stratum!r}: {pair!r}, lineage {lineage!r}")
    return strata


def total_work(bursts, field):
    counts = [getattr(burst, field) for burst in bursts]
    return None if None in counts else sum(counts)


def nearest_rank_p95(latencies):
    if not latencies or None in latencies:
        return None
    rank = (95 * len(latencies) + 99) // 100
    return sorted(latencies)[rank - 1]


def summarize(bursts):
    latencies = [latency for burst in bursts for latency in burst.latencies]
    return {
        "calls": len(latencies),
        "verified": sum(burst.verified for burst in bursts),
        "false_closures": sum(burst.false_closures for burst in bursts),
        "held": sum(burst.held for burst in bursts),
        "requests": total_work(bursts, "requests"),
        "http_bytes": total_work(bursts, "http_bytes"),
        "p95_ms": nearest_rank_p95(latencies),
    }


def choose_placement(pairs, summaries):
    if any(summary["false_closures"] for summary in summaries.values()):
        return "unresolved"
    if any(summary[field] is None for summary in summaries.values() for field in (*WORK, "p95_ms")):
        return "unresolved"

    for candidate, comparator in (ARMS, ARMS[::-1]):
        chosen, other = summaries[candidate], summaries[comparator]
        if (
            all(pair[candidate].verified >= pair[comparator].verified for pair in pairs)
            and all(chosen[field] <= other[field] for field in WORK)
            and any(chosen[field] < other[field] for field in WORK)
            and chosen["p95_ms"] <= other["p95_ms"] + LATENCY_MARGIN_MS
        ):
            return candidate
    return "unresolved"


def analyze(trace):
    strata = {}
    for stratum, matched_pairs in read_pairs(trace).items():
        pairs = list(matched_pairs.values())
        summaries = {arm: summarize([pair[arm] for pair in pairs]) for arm in ARMS}
        strata[stratum] = {"decision": choose_placement(pairs, summaries), "arms": summaries}
    return {"strata": strata}


def main():
    parser = argparse.ArgumentParser(description="Assess matched release-status bursts.")
    parser.add_argument("trace", help="path to a JSONL trace")
    args = parser.parse_args()
    try:
        with open(args.trace, encoding="utf-8") as trace:
            result = analyze(trace)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
