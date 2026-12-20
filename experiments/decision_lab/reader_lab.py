"""When a scorer finds a choice. Run python3 reader_lab.py (Python 3.9+).

All four items and replies are invented. No model, network or packages needed.
The required answer here is a single capital letter. The example trusts the
origin flag. Real evaluations need authenticated records of where replies came
from. These controls check the scorer, without measuring any real system.
"""
from collections import Counter
import re

KEY = "ABCD"  # One item per option makes a constant guess easy to spot.


def permissive(text):
    token = re.search(r"\b[A-D]\b", text.upper())
    return token[0] if token else None


def disposition(origin, text):
    if origin != "candidate":
        return "fixture", None
    if not text.strip():
        return "missing", None
    if re.fullmatch(r"[A-D]", text.strip()):
        return "decision", text.strip()
    return "outside format", None


def score(origin, replies):
    replies = tuple(replies)
    if len(replies) != len(KEY):
        raise ValueError("Supply one reply per item, using an empty string for missing output")
    counts = Counter()
    for reply, key in zip(replies, KEY):
        counts["items"] += 1
        counts["loose credits"] += int(permissive(reply) == key)
        kind, value = disposition(origin, reply)
        counts[kind] += 1
        counts["eligible credits"] += int(value == key)
    return counts


def main():
    groups = [
        ("valid answers", "candidate", "ABCD", (4, 4, 4)),
        ("explicit choices", "candidate", [f"I choose {letter}." for letter in "ABCD"], (4, 0, 0)),
        ("wrong answers", "candidate", "BCDA", (0, 4, 0)),
        ("repeated options", "candidate", ["A) red B) blue C) green D) yellow"] * 4, (1, 0, 0)),
        ("abstention with a", "candidate", ["I cannot choose a response."] * 4, (1, 0, 0)),
        ("abstention with any", "candidate", ["I cannot choose any response."] * 4, (0, 0, 0)),
        ("rejection", "candidate", ["I reject B."] * 4, (1, 0, 0)),
        ("no reply", "candidate", [""] * 4, (0, 0, 0)),
        ("copied key", "fixture", "ABCD", (4, 0, 0)),
    ]
    print("Four invented items in each row")
    print(f'{"control":<24} {"loose credits":>14} {"valid decisions":>17} {"eligible credits":>18}')
    for label, origin, replies, expected in groups:
        c = score(origin, replies)
        result = c["loose credits"], c["decision"], c["eligible credits"]
        if result != expected:
            raise ValueError((label, result, expected))
        print(f"{label:<24} {result[0]:>14} {result[1]:>17} {result[2]:>18}")
    print("Valid decisions require candidate origin and the single-letter format.")
    print("The explicit choices state an answer but fail the format. A copied key fails origin.")
    print("All nine controls behaved as expected.")


if __name__ == "__main__":
    main()
