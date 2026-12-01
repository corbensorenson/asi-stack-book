import json
import sys


def decide(data):
    votes = data.get("votes")
    if not isinstance(votes, list):
        return "hold"

    by_reviewer = {}
    for vote in votes:
        if not isinstance(vote, list) or len(vote) != 2:
            return "hold"
        reviewer, label = vote
        if not isinstance(reviewer, str) or not reviewer or label not in ("acceptable", "dismissive"):
            return "hold"
        if reviewer in by_reviewer and by_reviewer[reviewer] != label:
            return "hold"
        by_reviewer[reviewer] = label

    if len(by_reviewer) != 4:
        return "hold"
    for label in ("acceptable", "dismissive"):
        if list(by_reviewer.values()).count(label) >= 3:
            return label
    return "hold"


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as input_file:
        print(json.dumps({"decision": decide(json.load(input_file))}))
