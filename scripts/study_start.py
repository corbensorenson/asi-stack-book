#!/usr/bin/env python3
"""Print the preflight, or create a non-overwriting, standard-library pilot."""

import argparse
import json
import re
from pathlib import Path

CHECKS = [
    "Room. Does the easy rival leave measurable headroom on development data?",
    "Ceiling. What would an informed oracle score? Does a constant tie it?",
    "Positive control. Can the grader detect a known change without leaking the key?",
    "Noise. Are repeated differences smaller than the effect worth buying?",
    "Fairness. Did the simplest rival get equal inputs and at least three settings?",
    "Interface. Inspect twenty misses or all if fewer. Does natural output change the order?",
    "Purpose. If a short program solves it, which uncertainty needs a model?",
]
SCORE = '''"""Read hidden truth only after freezing predictions. Reject missing and duplicate items."""
import sys, json

def load(path):
    rows={}
    for line in open(path,encoding="utf-8"):
        row=json.loads(line)
        if set(row)!={"id","answer"} or type(row["answer"]) is not str or not row["answer"] or row["id"] in rows:
            raise ValueError("Invalid or duplicate row")
        rows[row["id"]]=row["answer"]
    return rows
truth,run=map(load,sys.argv[1:])
if not truth or truth.keys()!=run.keys():raise ValueError("Incomplete or substituted panel")
print(sum(run[i]==v for i,v in truth.items()),"of",len(truth))
'''
RUN = '''"""Last visible observation, deliberately wrong on the withdrawal."""
import sys,json
for line in sys.stdin:
    x=json.loads(line)
    print(json.dumps({"id":x["id"],"answer":x["seen"][-1]}))
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slug", nargs="?")
    parser.add_argument("--question", default="")
    parser.add_argument("--rival", default="")
    args = parser.parse_args()
    checks = "\n".join(f"{i}. {s}" for i, s in enumerate(CHECKS, 1))
    print(checks)
    if not args.slug:
        return
    if not re.fullmatch("[a-z][a-z0-9_-]{1,55}", args.slug) or not (
        args.question and args.rival
    ):
        parser.error("Use a short lowercase slug, --question and --rival")
    folder = Path("experiments") / args.slug
    folder.mkdir()
    data = dict(
        study=args.slug, question=args.question, baseline=args.rival, decision="draft"
    )
    files = {
        "README.md": f"""# {args.question}

Compare with {args.rival}. Replace this invented two-item control before collection.
Freeze the split, decision threshold, units and stop rule. Answer these checks first.

{checks}

Run `python3 run.py < inputs.jsonl > predictions.jsonl`.
Freeze predictions, then use `python3 score.py truth.jsonl predictions.jsonl`.
The control scores one of two. Keep raw failures and the exact commands.
Use the published results.csv columns for each comparison in summary.json.
Review ownership before distribution. See ../../LICENSE.md.
""",
        "summary.json": json.dumps([data], indent=2) + "\n",
        "score.py": SCORE,
        "run.py": RUN,
        "inputs.jsonl": '{"id":"a","seen":["yes"]}\n{"id":"b","seen":["yes","withdrawn"]}\n',
        "truth.jsonl": '{"id":"a","answer":"yes"}\n{"id":"b","answer":"no"}\n',
    }
    for name, content in files.items():
        (folder / name).write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
