import argparse
import json


def choose_route(records):
    if not records:
        return "hold"

    saved_evaluations = sum(record["is_repeat"] for record in records)
    if saved_evaluations * 5 >= len(records) and all(
        record["cached"] == record["reference"] for record in records
    ):
        return "candidate"

    if all(record["fresh"] == record["reference"] for record in records):
        return "baseline"

    return "hold"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("filename")
    args = parser.parse_args()

    with open(args.filename, encoding="utf-8") as input_file:
        records = json.load(input_file)

    print(json.dumps({"decision": choose_route(records)}))


if __name__ == "__main__":
    main()
