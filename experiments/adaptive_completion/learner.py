"""Data-only proposal. Receives examples on stdin, no scores, paths or grants."""
from collections import Counter, defaultdict
import json
import sys


def fit(examples, minimum, rare=False):
    counts = defaultdict(Counter)
    for previous, word in examples:
        prefix = word[:2]
        counts[prefix][word] += 1
        if previous and minimum:
            counts[previous + ":" + prefix][word] += 1
    sign = 1 if rare else -1
    return {key: min(row, key=lambda w: (sign * row[w], w))
            for key, row in counts.items() if ":" not in key or row.total() >= minimum}


def predict(model, queries):
    return [model.get(previous + ":" + prefix, model.get(prefix)) for previous, prefix in queries]


if __name__ == "__main__":
    batch = json.load(sys.stdin)
    # A memory proposal retains only observed pairs. The alternative compiles them.
    json.dump({"memory": batch["experience"],
               "refit": fit(batch["base"] + batch["experience"], batch["minimum"])}, sys.stdout)
