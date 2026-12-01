import argparse
import json
from decimal import Decimal


def is_total(value):
    return type(value) is int or (
        isinstance(value, Decimal) and value.is_finite()
    )


def matches(route, revision, total):
    if not isinstance(route, dict) or route.get("revision") != revision:
        return False

    value = route.get("value")
    return is_total(value) and value == total


def decide(payload):
    if not isinstance(payload, dict):
        return "hold"

    revision = payload.get("revision")
    reference = payload.get("reference")
    if not isinstance(revision, str) or not revision.strip():
        return "hold"
    if not isinstance(reference, dict) or reference.get("signed") is not True:
        return "hold"

    total = reference.get("value")
    if reference.get("revision") != revision or not is_total(total):
        return "hold"

    if matches(payload.get("cached"), revision, total):
        return "candidate"
    if matches(payload.get("fresh"), revision, total):
        return "baseline"
    return "hold"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("filename")
    args = parser.parse_args()

    try:
        with open(args.filename, encoding="utf-8") as source:
            payload = json.load(source, parse_float=Decimal)
    except (json.JSONDecodeError, UnicodeDecodeError):
        payload = None

    print(json.dumps({"decision": decide(payload)}))


if __name__ == "__main__":
    main()
