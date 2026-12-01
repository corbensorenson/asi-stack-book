import json
import sys


def decide(records):
    if not records:
        return "hold"

    cached_matches = all(row["cached"] == row["reference"] for row in records)
    enough_savings = sum(row["is_repeat"] for row in records) * 5 >= len(records)
    if cached_matches and enough_savings:
        return "candidate"
    if all(row["fresh"] == row["reference"] for row in records):
        return "baseline"
    return "hold"


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as source:
        records = json.load(source)
    print(json.dumps({"decision": decide(records)}))
