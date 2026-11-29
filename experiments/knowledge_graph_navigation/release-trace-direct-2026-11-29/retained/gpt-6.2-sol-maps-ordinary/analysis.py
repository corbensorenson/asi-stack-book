import argparse
import json
import math
from dataclasses import dataclass


ARMS = ("direct", "gateway")
WORK_METRICS = ("requests", "http_bytes")
LATENCY_MARGIN_MS = 3
EXIT_FIELDS = (
    "exit", "exit_code", "exit_status", "returncode", "return_code",
    "caller_exit", "caller_exit_code", "caller_exit_status",
)


@dataclass
class Burst:
    latencies: list[int | float | None]
    verified: int
    false_closures: int
    requests: int | None
    http_bytes: int | None


def read_burst(row):
    latencies = []
    verified = false_closures = 0
    for call in row["calls"]:
        if any(call.get(field) not in (None, 0) for field in EXIT_FIELDS):
            raise ValueError(f"caller {call.get('id')!r} has a nonzero exit")

        observation = call.get("observed_digest")
        expected = call["expected_digest"]
        if observation is not None:
            if observation == expected:
                verified += 1
            else:
                false_closures += 1

        latency = call.get("decision_ms")
        if latency is not None and (not math.isfinite(latency) or latency < 0):
            raise ValueError("invalid decision latency")
        latencies.append(latency)

    return Burst(latencies, verified, false_closures,
                 row.get("requests"), row.get("http_bytes"))


def read_trace(trace):
    strata = {}
    for number, line in enumerate(trace, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            arm = row["arm"]
            if arm not in ARMS:
                raise ValueError(f"unknown arm {arm!r}")
            pairs = strata.setdefault(row["stratum"], {})
            pair = pairs.setdefault((row["pair"], row["lineage"]), {})
            if arm in pair:
                raise ValueError(f"duplicate {arm} burst")
            pair[arm] = read_burst(row)
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"line {number}: {error}") from error

    for stratum, pairs in strata.items():
        for (pair_id, lineage), pair in pairs.items():
            if len(pair) != len(ARMS) or len(pair["direct"].latencies) != len(pair["gateway"].latencies):
                raise ValueError(f"unmatched burst in {stratum!r}: {pair_id!r}, lineage {lineage!r}")
    return strata


def known_sum(values):
    return None if None in values else sum(values)


def nearest_rank_p95(latencies):
    if not latencies or None in latencies:
        return None
    rank = (95 * len(latencies) + 99) // 100
    return sorted(latencies)[rank - 1]


def summarize(bursts):
    latencies = [latency for burst in bursts for latency in burst.latencies]
    verified = sum(burst.verified for burst in bursts)
    false_closures = sum(burst.false_closures for burst in bursts)
    return {
        "calls": len(latencies),
        "verified": verified,
        "false_closures": false_closures,
        "held": len(latencies) - verified - false_closures,
        "requests": known_sum([burst.requests for burst in bursts]),
        "http_bytes": known_sum([burst.http_bytes for burst in bursts]),
        "p95_ms": nearest_rank_p95(latencies),
    }


def choose_placement(pairs, arms):
    required = (*WORK_METRICS, "p95_ms")
    for metrics in arms.values():
        if metrics["false_closures"] or any(metrics[key] is None for key in required):
            return "unresolved"

    for candidate, baseline in (ARMS, ARMS[::-1]):
        preferred = arms[candidate]
        other = arms[baseline]
        if (
            all(pair[candidate].verified >= pair[baseline].verified for pair in pairs)
            and all(preferred[key] <= other[key] for key in WORK_METRICS)
            and any(preferred[key] < other[key] for key in WORK_METRICS)
            and preferred["p95_ms"] <= other["p95_ms"] + LATENCY_MARGIN_MS
        ):
            return candidate
    return "unresolved"


def analyze(trace):
    result = {}
    for stratum, matched in read_trace(trace).items():
        pairs = matched.values()
        arms = {arm: summarize([pair[arm] for pair in pairs]) for arm in ARMS}
        result[stratum] = {"decision": choose_placement(pairs, arms), "arms": arms}
    return {"strata": result}


def main():
    parser = argparse.ArgumentParser(description="Assess matched release-status bursts.")
    parser.add_argument("trace", type=argparse.FileType("r", encoding="utf-8"))
    args = parser.parse_args()
    try:
        with args.trace as trace:
            result = analyze(trace)
        print(json.dumps(result, allow_nan=False))
    except (OSError, TypeError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
