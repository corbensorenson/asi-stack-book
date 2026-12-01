import json
import math
import sys


def valid_total(value):
    return type(value) in (int, float) and (type(value) is int or math.isfinite(value))


def decide(payload):
    if not isinstance(payload, dict):
        return "hold"
    revision = payload.get("revision")
    reference = payload.get("reference")
    if (not isinstance(revision, str) or not revision
            or not isinstance(reference, dict)
            or reference.get("revision") != revision
            or reference.get("signed") is not True
            or not valid_total(reference.get("value"))):
        return "hold"

    def eligible(route):
        return (isinstance(route, dict)
                and route.get("revision") == revision
                and valid_total(route.get("value"))
                and route["value"] == reference["value"])

    if eligible(payload.get("cached")):
        return "candidate"
    if eligible(payload.get("fresh")):
        return "baseline"
    return "hold"


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as source:
        data = json.load(source)
    print(json.dumps({"decision": decide(data)}))
