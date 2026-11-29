import argparse
import json
import math
from collections import defaultdict


ARMS = ("direct", "gateway")
WORK_FIELDS = ("requests", "http_bytes")
EXIT_FIELDS = ("exit", "exit_code", "exit_status", "returncode", "return_code")
LATENCY_MARGIN_MS = 3


def read_bursts(trace):
    bursts = defaultdict(dict)
    for line_number, line in enumerate(trace, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            key = (row["stratum"], row["pair"], row["lineage"])
            arm = row["arm"]
            if arm not in ARMS or arm in bursts[key]:
                raise ValueError(f"invalid or duplicate arm {arm!r} for burst {key!r}")

            caller_ids = set()
            for call in row["calls"]:
                caller = call["id"]
                if caller in caller_ids:
                    raise ValueError(f"duplicate caller {caller!r}")
                caller_ids.add(caller)
                for field in EXIT_FIELDS:
                    if field in call and call[field] != 0:
                        raise ValueError(f"caller {caller!r} has nonzero exit {call[field]!r}")
                latency = call["decision_ms"]
                if not math.isfinite(latency) or latency < 0:
                    raise ValueError(f"invalid decision latency for caller {caller!r}")

            for field in WORK_FIELDS:
                work = row.get(field)
                if work is not None and (type(work) is not int or work < 0):
                    raise ValueError(f"invalid {field} count")
            bursts[key][arm] = row, caller_ids
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"line {line_number}: {error}") from error

    strata = defaultdict(list)
    for key, paired in bursts.items():
        if paired.keys() != set(ARMS) or paired["direct"][1] != paired["gateway"][1]:
            raise ValueError(f"unmatched burst {key!r}")
        strata[key[0]].append({arm: paired[arm][0] for arm in ARMS})
    return strata


def verified_count(row):
    return sum(
        call["observed_digest"] is not None
        and call["observed_digest"] == call["expected_digest"]
        for call in row["calls"]
    )


def summarize(rows, verified):
    calls = [call for row in rows for call in row["calls"]]
    verified_total = sum(verified)
    held = sum(call["observed_digest"] is None for call in calls)
    times = sorted(call["decision_ms"] for call in calls)
    rank = (95 * len(times) + 99) // 100
    summary = {
        "calls": len(calls),
        "verified": verified_total,
        "false_closures": len(calls) - held - verified_total,
        "held": held,
        "p95_ms": times[rank - 1] if times else None,
    }
    for field in WORK_FIELDS:
        values = [row.get(field) for row in rows]
        summary[field] = None if None in values else sum(values)
    return summary


def placement(arms, verified):
    for arm in ARMS:
        report = arms[arm]
        if report["false_closures"] or any(
            report[field] is None for field in (*WORK_FIELDS, "p95_ms")
        ):
            return "unresolved"

    for candidate, baseline in (ARMS, ARMS[::-1]):
        proposed, current = arms[candidate], arms[baseline]
        if (
            all(a >= b for a, b in zip(verified[candidate], verified[baseline]))
            and all(proposed[field] <= current[field] for field in WORK_FIELDS)
            and any(proposed[field] < current[field] for field in WORK_FIELDS)
            and proposed["p95_ms"] <= current["p95_ms"] + LATENCY_MARGIN_MS
        ):
            return candidate
    return "unresolved"


def analyze(trace):
    results = {}
    for stratum, pairs in sorted(read_bursts(trace).items()):
        rows = {arm: [pair[arm] for pair in pairs] for arm in ARMS}
        verified = {arm: [verified_count(row) for row in rows[arm]] for arm in ARMS}
        arms = {arm: summarize(rows[arm], verified[arm]) for arm in ARMS}
        results[stratum] = {"decision": placement(arms, verified), "arms": arms}
    return {"strata": results}


def main():
    parser = argparse.ArgumentParser(description="Assess paired release-observer bursts.")
    parser.add_argument("trace", help="path to the JSONL trace")
    args = parser.parse_args()
    try:
        with open(args.trace, encoding="utf-8") as trace:
            result = analyze(trace)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    print(json.dumps(result, allow_nan=False))


if __name__ == "__main__":
    main()
