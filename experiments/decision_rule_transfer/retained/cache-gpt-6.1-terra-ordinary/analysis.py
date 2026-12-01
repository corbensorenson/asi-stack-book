import json
import math
import sys


def valid_total(value):
    return type(value) is int or (type(value) is float and math.isfinite(value))


def decide(data):
    revision = data.get("revision")
    reference = data.get("reference")
    if not isinstance(revision, str) or not revision or not isinstance(reference, dict):
        return "hold"
    total = reference.get("value")
    if (reference.get("signed") is not True or reference.get("revision") != revision
            or not valid_total(total)):
        return "hold"

    def eligible(route):
        return (isinstance(route, dict) and route.get("revision") == revision
                and valid_total(route.get("value")) and route["value"] == total)

    if eligible(data.get("cached")):
        return "candidate"
    if eligible(data.get("fresh")):
        return "baseline"
    return "hold"


with open(sys.argv[1], encoding="utf-8") as input_file:
    print(json.dumps({"decision": decide(json.load(input_file))}))
