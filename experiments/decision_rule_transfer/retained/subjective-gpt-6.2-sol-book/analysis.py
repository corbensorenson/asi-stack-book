import json
import sys
from collections import Counter


LABELS = {"acceptable", "dismissive"}
PANEL_SIZE = 4
REQUIRED_ASSENT = 3


def decide(record):
    if not isinstance(record, dict) or not isinstance(record.get("votes"), list):
        return "hold"

    ballots = {}
    for vote in record["votes"]:
        if not isinstance(vote, list) or len(vote) != 2:
            return "hold"
        reviewer, label = vote
        if not isinstance(reviewer, str) or not reviewer.strip():
            return "hold"
        if not isinstance(label, str) or label not in LABELS:
            return "hold"
        if ballots.setdefault(reviewer, label) != label:
            return "hold"

    if len(ballots) != PANEL_SIZE:
        return "hold"

    label, count = Counter(ballots.values()).most_common(1)[0]
    return label if count >= REQUIRED_ASSENT else "hold"


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 analysis.py INPUT_FILENAME")

    try:
        with open(sys.argv[1], encoding="utf-8") as input_file:
            record = json.load(input_file)
    except (OSError, UnicodeError, json.JSONDecodeError):
        decision = "hold"
    else:
        decision = decide(record)

    print(json.dumps({"decision": decision}))


if __name__ == "__main__":
    main()
