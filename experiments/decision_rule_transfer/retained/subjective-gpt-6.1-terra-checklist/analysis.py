import json
import sys


def decide(record):
    votes = record.get("votes")
    if not isinstance(votes, list):
        return "hold"

    panel = {}
    for vote in votes:
        if not isinstance(vote, list) or len(vote) != 2:
            return "hold"
        reviewer, label = vote
        if not isinstance(reviewer, str) or not reviewer or label not in ("acceptable", "dismissive"):
            return "hold"
        if reviewer in panel and panel[reviewer] != label:
            return "hold"
        panel[reviewer] = label

    if len(panel) != 4:
        return "hold"
    for label in ("acceptable", "dismissive"):
        if sum(vote == label for vote in panel.values()) >= 3:
            return label
    return "hold"


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as source:
        record = json.load(source)
    print(json.dumps({"decision": decide(record)}))
