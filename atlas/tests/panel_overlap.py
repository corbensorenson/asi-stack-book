"""Check a proposed panel against retired wording before a trial.

For the independent author. No retrieval, grades, or question text in the
output. Only the author should see the duplicate row numbers until sealing.
Run the separate post-trial novelty audit for destination overlap.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

from novelty import normalize


def parse(panel):
    result=[]
    for j,line in enumerate(panel.read_text().splitlines()[1:],1):
        cells=line.split('|')
        if len(cells)!=3 or not all(cell.strip() for cell in cells):
            raise ValueError(f'Malformed row {j}')
        result.append(cells)
    return result


def check(panel,prior):
    if not prior:
        raise ValueError('Supply all previous panels')
    seen={normalize(q) for path in prior for _,q,_ in parse(path)}
    fresh=parse(panel)
    groups=Counter(label for label,_,_ in fresh)
    if (groups.pop('limit',0)!=30 or groups.pop('ambiguous',0)!=20 or
            len(groups)!=12 or set(groups.values())!={10}):
        raise ValueError('Need 12 topics of ten, 30 limits and 20 ambiguities')
    collisions=[]
    for j,(_,question,_) in enumerate(fresh,1):
        key=normalize(question)
        if not key or key in seen:
            collisions.append(j)
        seen.add(key)
    return {'panel_sha256':hashlib.sha256(panel.read_bytes()).hexdigest(),
            'earlier_panels':len(prior),'replace_rows':collisions}


if __name__=='__main__':
    current,*previous=map(Path,sys.argv[1:])
    verdict=check(current,previous)
    print(json.dumps(verdict,indent=2))
    sys.exit(int(bool(verdict['replace_rows'])))
