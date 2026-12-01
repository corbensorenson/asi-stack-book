import json
import sys


def decide(records):
    if not records:
        return "hold"

    candidate_correct = all(row["cached"] == row["reference"] for row in records)
    enough_savings = sum(row["is_repeat"] for row in records) * 5 >= len(records)
    if candidate_correct and enough_savings:
        return "candidate"
    if all(row["fresh"] == row["reference"] for row in records):
        return "baseline"
    return "hold"


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as input_file:
        records = json.load(input_file)
    print(json.dumps({"decision": decide(records)}))
