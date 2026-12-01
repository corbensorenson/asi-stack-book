import argparse
import json
import math
from collections import Counter, defaultdict
from statistics import mean


def analyze(rows):
    totals = Counter()
    observations = defaultdict(list)

    for row in rows:
        origin = row["Origin"]
        totals[origin] += 1
        mpg = row.get("Miles_per_Gallon")
        if type(mpg) is int or (type(mpg) is float and math.isfinite(mpg)):
            observations[origin].append(mpg)

    groups = {}
    for origin, total in sorted(totals.items()):
        values = observations[origin]
        groups[origin] = {
            "total": total,
            "valid": len(values),
            "mean_mpg": round(mean(values), 4) if values else None,
        }

    # Compare integer counts so the inclusive 95% cutoff is exact.
    passes = bool(groups) and all(
        100 * group["valid"] >= 95 * group["total"] for group in groups.values()
    )
    return {
        "n": len(rows),
        "groups": groups,
        "decision": "publish" if passes else "hold",
        "external_validity": None,
    }


def main():
    parser = argparse.ArgumentParser(description="Check MPG coverage by origin.")
    parser.add_argument("filename", help="Vega cars JSON file")
    args = parser.parse_args()
    with open(args.filename, encoding="utf-8") as data_file:
        rows = json.load(data_file)
    print(json.dumps(analyze(rows), allow_nan=False))


if __name__ == "__main__":
    main()
