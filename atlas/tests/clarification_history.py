"""Describe repeated clarification text on independently judged, retired panels.

Usage: python atlas/tests/clarification_history.py <trial-dir> [<trial-dir> ...]
The inputs stay private. No question or reviewer text enters the aggregate.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys


def summarize(folders, client):
    groups = defaultdict(list)
    for folder in folders:
        rows = json.loads((folder/'latest.json').read_bytes())['rows']
        grades = json.loads((folder/'decision.json').read_bytes())['results'][client]
        accepted = 0
        count = 0
        for i,row in enumerate(rows,1):
            if row['g'] != 'ambiguous':
                continue
            passed = i not in grades['miss']
            count += 1
            accepted += int(passed)
            groups[row[client]['limit']].append((passed, i in grades['disputed']))
        if count != 20 or accepted != grades['counts']['ambiguous']:
            raise ValueError('Mismatched judgment totals in '+folder.name)
    result = defaultdict(Counter)
    for text, observations in groups.items():
        n = len(observations)
        wins = sum(ok for ok,_ in observations)
        if '?' not in text:
            kind = 'no question mark'
        elif n == 1:
            kind = 'unique'
        elif wins == n:
            kind = 'repeated, all accepted'
        elif wins == 0:
            kind = 'repeated, none accepted'
        else:
            kind = 'repeated, mixed'
        result[kind].update(responses=1, questions=n, accepted=wins,
                            disputed=sum(d for _,d in observations))
    return dict(result)


if __name__ == '__main__':
    trials = [Path(f).resolve() for f in sys.argv[1:]]
    if not trials or len(set(trials)) != len(trials):
        raise SystemExit('Supply distinct trial directories')
    for k in ('cli','browser','tool'):
        print(k,json.dumps(summarize(trials,k),sort_keys=True))
