import argparse
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path


ARMS = ("direct", "gateway")
OUTCOMES = ("verified", "false_closures", "held")
WORK = ("requests", "http_bytes")
EXIT_FIELDS = ("exit", "exit_code", "exit_status", "returncode", "return_code")
LATENCY_MARGIN_MS = Decimal(3)


def summarize_burst(record):
    burst = dict.fromkeys(OUTCOMES, 0)
    burst.update({metric: record.get(metric) for metric in WORK})
    burst["latencies"] = []
    for call in record["calls"]:
        if any(call.get(field) not in (None, 0) for field in EXIT_FIELDS):
            raise ValueError(f"caller {call.get('id')!r} exited nonzero")

        expected = call["expected_digest"]
        observed = call["observed_digest"]
        if observed is None:
            burst["held"] += 1
        elif observed == expected:
            burst["verified"] += 1
        else:
            burst["false_closures"] += 1
        burst["latencies"].append(call.get("decision_ms"))
    return burst


def read_pairs(lines):
    pairs = defaultdict(dict)
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
            key = (record["stratum"], record["pair"], record["lineage"])
            arm = record["arm"]
            if arm not in ARMS:
                raise ValueError(f"unknown arm {arm!r}")
            if arm in pairs[key]:
                raise ValueError(f"duplicate {arm} burst for {key!r}")
            pairs[key][arm] = summarize_burst(record)
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"line {number}: {error}") from error

    strata = defaultdict(list)
    for key, pair in pairs.items():
        if len(pair) != len(ARMS):
            raise ValueError(f"unmatched burst for {key!r}")
        strata[key[0]].append(pair)
    return strata


def nearest_rank_p95(latencies):
    if not latencies or None in latencies:
        return None
    rank = (95 * len(latencies) + 99) // 100
    return sorted(latencies)[rank - 1]


def summarize_arm(bursts):
    latencies = [ms for burst in bursts for ms in burst["latencies"]]
    result = {"calls": len(latencies)}
    result.update(
        (outcome, sum(burst[outcome] for burst in bursts)) for outcome in OUTCOMES
    )
    for metric in WORK:
        values = [burst[metric] for burst in bursts]
        result[metric] = None if None in values else sum(values)
    result["p95_ms"] = nearest_rank_p95(latencies)
    return result


def choose_arm(pairs, arms):
    for totals in arms.values():
        if totals["false_closures"] or any(
            totals[metric] is None for metric in (*WORK, "p95_ms")
        ):
            return "unresolved"

    for candidate, other in (ARMS, ARMS[::-1]):
        totals, baseline = arms[candidate], arms[other]
        if (
            all(pair[candidate]["verified"] >= pair[other]["verified"] for pair in pairs)
            and all(totals[metric] <= baseline[metric] for metric in WORK)
            and any(totals[metric] < baseline[metric] for metric in WORK)
            and Decimal(str(totals["p95_ms"]))
            <= Decimal(str(baseline["p95_ms"])) + LATENCY_MARGIN_MS
        ):
            return candidate
    return "unresolved"


def analyze(lines):
    strata = {}
    for stratum, pairs in read_pairs(lines).items():
        arms = {
            arm: summarize_arm([pair[arm] for pair in pairs]) for arm in ARMS
        }
        strata[stratum] = {"decision": choose_arm(pairs, arms), "arms": arms}
    return {"strata": strata}


def main():
    parser = argparse.ArgumentParser(description="Analyze matched release-status bursts.")
    parser.add_argument("trace", type=Path)
    args = parser.parse_args()
    try:
        with args.trace.open(encoding="utf-8") as trace:
            result = analyze(trace)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
