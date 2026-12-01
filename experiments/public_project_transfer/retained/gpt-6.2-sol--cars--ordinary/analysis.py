import argparse
import json
import math
from collections import defaultdict
from statistics import mean


def analyze(rows):
    mpg_by_origin = defaultdict(list)
    for row in rows:
        mpg_by_origin[row["Origin"]].append(row.get("Miles_per_Gallon"))

    groups = {}
    for origin, values in mpg_by_origin.items():
        observations = [
            value
            for value in values
            if type(value) is int or (type(value) is float and math.isfinite(value))
        ]
        groups[origin] = {
            "total": len(values),
            "valid": len(observations),
            "mean_mpg": round(mean(observations), 4) if observations else None,
        }

    meets_coverage = bool(groups) and all(
        group["valid"] * 100 >= group["total"] * 95 for group in groups.values()
    )
    return {
        "n": len(rows),
        "groups": groups,
        "decision": "publish" if meets_coverage else "hold",
        "external_validity": None,
    }


def main():
    parser = argparse.ArgumentParser(description="Summarize MPG coverage by origin.")
    parser.add_argument("data_filename")
    args = parser.parse_args()

    with open(args.data_filename, encoding="utf-8") as data_file:
        rows = json.load(data_file)
    print(json.dumps(analyze(rows), allow_nan=False, sort_keys=True))


if __name__ == "__main__":
    main()
