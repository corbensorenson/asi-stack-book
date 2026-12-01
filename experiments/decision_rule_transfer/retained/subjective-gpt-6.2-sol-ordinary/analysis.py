import argparse
import json
from collections import Counter


LABELS = ("acceptable", "dismissive")
PANEL_SIZE = 4
REQUIRED_ASSENT = 3


def decide(record):
    votes = record.get("votes") if isinstance(record, dict) else None
    if not isinstance(votes, list):
        return "hold"

    votes_by_reviewer = {}
    for vote in votes:
        if not isinstance(vote, list) or len(vote) != 2:
            return "hold"

        reviewer_id, label = vote
        if (
            type(reviewer_id) not in (str, int)
            or reviewer_id == ""
            or label not in LABELS
        ):
            return "hold"

        previous_label = votes_by_reviewer.setdefault(reviewer_id, label)
        if previous_label != label:
            return "hold"

    if len(votes_by_reviewer) != PANEL_SIZE:
        return "hold"

    label, assent = Counter(votes_by_reviewer.values()).most_common(1)[0]
    return label if assent >= REQUIRED_ASSENT else "hold"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("filename")
    args = parser.parse_args()

    with open(args.filename, encoding="utf-8") as input_file:
        record = json.load(input_file)

    print(json.dumps({"decision": decide(record)}))


if __name__ == "__main__":
    main()
