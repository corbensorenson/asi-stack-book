"""Recent marked user-turn retrieval on a pinned LongMemEval oracle subset."""

from collections import Counter
from pathlib import Path
import csv
import hashlib
import json
import math
import re
import sys


def words(s):
    return re.findall(r"\w+", s.casefold())


def rank(item):
    docs = [
        (i, t)
        for i, session in enumerate(item["haystack_sessions"])
        for t in session
        if t["role"] == "user"
    ]
    assert len(item["haystack_dates"]) == 2
    assert item["haystack_dates"][0] < item["haystack_dates"][1]
    query = sorted(set(words(item["question"])))
    bags = [Counter(words(t["content"])) for _, t in docs]
    n = len(bags)
    mean = sum(b.total() for b in bags) / n
    freq = Counter(t for bag in bags for t in bag)
    scores = [
        sum(
            math.log(1 + (n - freq[t] + 0.5) / (freq[t] + 0.5))
            * bag[t]
            * 2.2
            / (bag[t] + 1.2 * (0.25 + 0.75 * bag.total() / mean))
            for t in query
        )
        for bag in bags
    ]
    recent = [j for j, (i, _) in enumerate(docs) if i == 1]
    best = max(recent, key=scores.__getitem__)
    choices = [
        recent[-1],
        max(range(n), key=scores.__getitem__),
        best,
        best if scores[best] > 0 else None,
    ]
    gold = {j for j in recent if docs[j][1].get("has_answer")}
    return gold, choices


def main(path):
    raw = path.read_bytes()
    if (
        hashlib.sha256(raw).hexdigest()
        != "821a2034d219ab45846873dd14c14f12cfe7776e73527a483f9dac095d38620c"
    ):
        raise ValueError("Check the snapshot and the scoring protocol")
    panel = [
        rank(q) for q in json.loads(raw) if q["question_type"] == "knowledge-update"
    ]
    assert len(panel) == 78 and sum(bool(g) for g, _ in panel) == 72
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        [
            "method",
            "hits_of_72",
            "offers_on_6_unmarked",
            "gain_vs_scoped",
            "loss_vs_scoped",
        ]
    )
    for i, name in enumerate(["last", "BM25", "BM25 recent", "recent plus veto"]):
        w.writerow(
            [
                name,
                sum(c[i] in g for g, c in panel),
                sum(c[i] is not None for g, c in panel if not g),
                sum(c[i] in g and c[2] not in g for g, c in panel),
                sum(c[i] not in g and c[2] in g for g, c in panel),
            ]
        )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
