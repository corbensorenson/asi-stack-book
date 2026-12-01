import json
import sys


def choose_route(records):
    if not isinstance(records, list) or not records:
        return "hold"

    fresh_matches = True
    cached_matches = True
    saved_evaluations = 0

    for record in records:
        if not isinstance(record, dict):
            return "hold"

        reference = record.get("reference")
        if not isinstance(reference, bool):
            return "hold"

        fresh_matches = fresh_matches and record.get("fresh") is reference
        cached_matches = cached_matches and record.get("cached") is reference
        if record.get("is_repeat") is True:
            saved_evaluations += 1

    if cached_matches and saved_evaluations * 5 >= len(records):
        return "candidate"
    if fresh_matches:
        return "baseline"
    return "hold"


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 analysis.py INPUT.json")

    with open(sys.argv[1], encoding="utf-8") as source:
        records = json.load(source)

    print(json.dumps({"decision": choose_route(records)}))


if __name__ == "__main__":
    main()
