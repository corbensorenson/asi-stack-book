"""Stress test for dependence on one distinctive word in a book question.

Do not treat omissions as paraphrases. Dropping a word can change the answer
or make the question impossible. This measures source recall, never relevance.
"""
import csv
from collections import Counter
import json
from pathlib import Path
import re
import runpy
import sys

from passage_recall import examples


def tokens(text):
    return re.finditer(r"[^\W\d_]{4,}", text.casefold())


def compare(roots, target):
    volumes = json.loads((roots[0] / "agent/sections.json").read_bytes())["volumes"]
    frequency = Counter()
    for v in volumes:
        for part in v["sections"]:
            body = json.loads((roots[0] / part["file"]).read_bytes())["text"]
            frequency.update({token.group() for token in tokens(body)})
    readers = [runpy.run_path(str(root / "explore/lookup.py"))["Reader"](str(root)) for root in roots]
    questions = examples(roots[0])
    for root in roots[1:]:
        if questions != examples(root):
            raise ValueError("Source questions differ")
    counts = Counter()
    with target.open("x", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["original", "section", "removed", "document_frequency", "remaining",
                         "before", "after", "first_before", "second_before", "first_after", "second_after"])
        for url, question in questions:
            if len(question.casefold()) != len(question):
                continue
            word = min(tokens(question), key=lambda m: frequency[m.group()], default=None)
            if word is None:
                continue
            query = " ".join((question[:word.start()] + " " + question[word.end():]).split())
            pairs = []
            for reader in readers:
                rows, _ = reader.search(query)
                pairs.append(([row[2] for row in rows] + ["", ""])[:2])
            flags = tuple(int(url in pair) for pair in pairs)
            counts[flags] += 1
            writer.writerow([question, url, word.group(), frequency[word.group()], query,
                             *flags, *pairs[0], *pairs[1]])
    print("Paired word removal, before and after", sum(counts.values()), sorted(counts.items()))


if __name__ == "__main__":
    old, new, target = map(Path, sys.argv[1:])
    compare([old, new], target)
