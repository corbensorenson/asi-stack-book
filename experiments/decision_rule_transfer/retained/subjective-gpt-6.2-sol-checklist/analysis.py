import json
import sys
from collections import Counter


LABELS = ("acceptable", "dismissive")


def decide(record):
    if not isinstance(record, dict) or not isinstance(record.get("votes"), list):
        return "hold"

    panel = {}
    for vote in record["votes"]:
        if not isinstance(vote, list) or len(vote) != 2:
            return "hold"
        reviewer, label = vote
        if not isinstance(reviewer, str) or not reviewer.strip() or label not in LABELS:
            return "hold"
        if reviewer in panel and panel[reviewer] != label:
            return "hold"
        panel[reviewer] = label

    if len(panel) != 4:
        return "hold"

    counts = Counter(panel.values())
    for label in LABELS:
        if counts[label] >= 3:
            return label
    return "hold"


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 analysis.py INPUT.json")

    try:
        with open(sys.argv[1], encoding="utf-8") as source:
            record = json.load(source)
    except (OSError, ValueError):
        record = None

    print(json.dumps({"decision": decide(record)}))


if __name__ == "__main__":
    main()
