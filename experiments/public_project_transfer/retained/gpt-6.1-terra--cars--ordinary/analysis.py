#!/usr/bin/env python3
"""Summarize finite numeric MPG observations by origin from a JSON array."""
import json
import math
import sys


def main(filename):
    with open(filename, encoding="utf-8") as source:
        rows = json.load(source)
    if not isinstance(rows, list):
        raise ValueError("data must be a JSON array of records")

    grouped = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("Origin"), str):
            raise ValueError("every record must have a string Origin")
        group = grouped.setdefault(row["Origin"], {"total": 0, "values": []})
        group["total"] += 1
        mpg = row.get("Miles_per_Gallon")
        if isinstance(mpg, (int, float)) and not isinstance(mpg, bool) and math.isfinite(mpg):
            group["values"].append(mpg)

    groups = {}
    for origin, group in sorted(grouped.items()):
        values = group["values"]
        groups[origin] = {
            "total": group["total"],
            "valid": len(values),
            "mean_mpg": round(math.fsum(values) / len(values), 4) if values else None,
        }
    publish = bool(groups) and all(g["valid"] * 100 >= 95 * g["total"] for g in groups.values())
    print(json.dumps({"n": len(rows), "groups": groups,
                      "decision": "publish" if publish else "hold",
                      "external_validity": None}, allow_nan=False))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python analysis.py DATA_FILENAME")
    main(sys.argv[1])
