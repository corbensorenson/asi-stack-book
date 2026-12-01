#!/usr/bin/env python3
"""Summarize MPG by origin and apply the per-origin coverage gate."""
import json
import math
import sys


def analyze(records):
    groups = {}
    for row in records:
        origin = row.get("Origin")
        if not isinstance(origin, str):
            raise ValueError("Every record must have a string Origin")
        group = groups.setdefault(origin, {"total": 0, "valid": 0, "values": []})
        group["total"] += 1
        mpg = row.get("Miles_per_Gallon")
        if isinstance(mpg, (int, float)) and not isinstance(mpg, bool) and math.isfinite(mpg):
            group["valid"] += 1
            group["values"].append(mpg)

    eligible = bool(groups) and all(g["valid"] * 100 >= g["total"] * 95 for g in groups.values())
    output_groups = {}
    for origin, group in groups.items():
        output_groups[origin] = {
            "total": group["total"],
            "valid": group["valid"],
            "mean_mpg": round(math.fsum(group["values"]) / group["valid"], 4) if group["valid"] else None,
        }
    return {"n": len(records), "groups": output_groups,
            "decision": "publish" if eligible else "hold", "external_validity": None}


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 analysis.py DATA_FILENAME")
    with open(sys.argv[1], encoding="utf-8") as data_file:
        records = json.load(data_file)
    if not isinstance(records, list) or any(not isinstance(row, dict) for row in records):
        raise ValueError("Input must be a JSON array of records")
    print(json.dumps(analyze(records), allow_nan=False))


if __name__ == "__main__":
    main()
