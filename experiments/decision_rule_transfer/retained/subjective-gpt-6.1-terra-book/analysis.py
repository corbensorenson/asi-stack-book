import json
import sys
from collections import Counter


def decide(record):
    labels = {"acceptable", "dismissive"}
    if not isinstance(record, dict):
        return "hold"
    votes = record.get("votes")
    if not isinstance(votes, list) or len(votes) != 4:
        return "hold"

    reviewers = set()
    counts = Counter()
    for vote in votes:
        if not isinstance(vote, (list, tuple)) or len(vote) != 2:
            return "hold"
        reviewer, label = vote
        if not isinstance(reviewer, str) or not reviewer or not isinstance(label, str) or label not in labels:
            return "hold"
        if reviewer in reviewers:
            return "hold"
        reviewers.add(reviewer)
        counts[label] += 1

    return next ( (label for label, count in counts.items() if count >= 3), "hold")


def main():
    with open(sys.argv[1], encoding="utf-8") as source:
        record = json.load(source)
    print(json.dumps({"decision": decide(record)}))


if __name__ == "__main__":
    main()
