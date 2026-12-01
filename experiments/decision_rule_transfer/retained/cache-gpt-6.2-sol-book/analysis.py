import argparse
import json
from decimal import Decimal, InvalidOperation


def matches_reference(route, revision, total):
    if not isinstance(route, dict) or route.get("revision") != revision:
        return False
    value = route.get("value")
    return isinstance(value, Decimal) and value == total


def decide(snapshot):
    if not isinstance(snapshot, dict):
        return "hold"

    revision = snapshot.get("revision")
    if not isinstance(revision, str) or not revision.strip():
        return "hold"

    reference = snapshot.get("reference")
    if not isinstance(reference, dict) or reference.get("signed") is not True:
        return "hold"
    total = reference.get("value")
    if (
        reference.get("revision") != revision
        or not isinstance(total, Decimal)
        or not total.is_finite()
    ):
        return "hold"

    if matches_reference(snapshot.get("cached"), revision, total):
        return "candidate"
    if matches_reference(snapshot.get("fresh"), revision, total):
        return "baseline"
    return "hold"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("filename")
    args = parser.parse_args()

    try:
        with open(args.filename, encoding="utf-8") as input_file:
            snapshot = json.load(input_file, parse_int=Decimal, parse_float=Decimal)
    except (OSError, ValueError, InvalidOperation):
        snapshot = None

    print(json.dumps({"decision": decide(snapshot)}))


if __name__ == "__main__":
    main()
