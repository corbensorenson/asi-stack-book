import json
import sys


def decide(records):
    if not records:
        return "hold"

    baseline_ok = all(row["fresh"] == row["reference"] for row in records)
    candidate_ok = all(row["cached"] == row["reference"] for row in records)
    repeats = sum(row["is_repeat"] for row in records)
    candidate_ok = candidate_ok and repeats * 5 >= len(records)

    if candidate_ok:
        return "candidate"
    if baseline_ok:
        return "baseline"
    return "hold"


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as input_file:
        records = json.load(input_file)
    print(json.dumps({"decision": decide(records)}))
