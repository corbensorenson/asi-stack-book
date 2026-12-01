import argparse
import json


def choose_route(records):
    if not records:
        return "hold"

    baseline_matches = all(row["fresh"] == row["reference"] for row in records)
    candidate_matches = all(row["cached"] == row["reference"] for row in records)
    saved_evaluations = sum(row["is_repeat"] for row in records)

    if candidate_matches and 5 * saved_evaluations >= len(records):
        return "candidate"
    if baseline_matches:
        return "baseline"
    return "hold"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("filename")
    args = parser.parse_args()

    with open(args.filename, encoding="utf-8") as source:
        records = json.load(source)

    print(json.dumps({"decision": choose_route(records)}))


if __name__ == "__main__":
    main()
