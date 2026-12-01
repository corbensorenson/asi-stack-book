import json
import math
import sys


def decide(data):
    if not isinstance(data, dict):
        return "hold"
    revision = data.get("revision")
    reference = data.get("reference")
    if not isinstance(revision, str) or not revision or not isinstance(reference, dict):
        return "hold"
    value = reference.get("value")
    if (
        reference.get("revision") != revision
        or reference.get("signed") is not True
        or isinstance(value, bool)
        or not isinstance(value, (int, float))
        or (isinstance(value, float) and not math.isfinite(value))
    ):
        return "hold"

    def eligible(route):
        if not isinstance(route, dict) or route.get("revision") != revision:
            return False
        result = route.get("value")
        return (
            not isinstance(result, bool)
            and isinstance(result, (int, float))
            and result == value
        )

    if eligible(data.get("cached")):
        return "candidate"
    if eligible(data.get("fresh")):
        return "baseline"
    return "hold"


def main():
    try:
        with open(sys.argv[1], encoding="utf-8") as source:
            data = json.load(source)
        decision = decide(data)
    except (IndexError, OSError, ValueError):
        decision = "hold"
    print(json.dumps({"decision": decision}))


if __name__ == "__main__":
    main()
