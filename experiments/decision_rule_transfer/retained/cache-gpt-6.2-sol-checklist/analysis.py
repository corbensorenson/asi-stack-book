import json
import sys
from decimal import Decimal


def matches(route, revision, total):
    return (
        isinstance(route, dict)
        and route.get("revision") == revision
        and isinstance(route.get("value"), Decimal)
        and route["value"] == total
    )


def decide(snapshot):
    if not isinstance(snapshot, dict):
        return "hold"

    revision = snapshot.get("revision")
    reference = snapshot.get("reference")
    if not isinstance(revision, str) or not revision or not isinstance(reference, dict):
        return "hold"

    total = reference.get("value")
    if (
        reference.get("signed") is not True
        or reference.get("revision") != revision
        or not isinstance(total, Decimal)
        or not total.is_finite()
    ):
        return "hold"

    baseline_eligible = matches(snapshot.get("fresh"), revision, total)
    candidate_eligible = matches(snapshot.get("cached"), revision, total)
    if candidate_eligible:
        return "candidate"
    if baseline_eligible:
        return "baseline"
    return "hold"


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 analysis.py INPUT_FILE")

    with open(sys.argv[1], encoding="utf-8") as input_file:
        snapshot = json.load(input_file, parse_int=Decimal, parse_float=Decimal)
    print(json.dumps({"decision": decide(snapshot)}))


if __name__ == "__main__":
    main()
