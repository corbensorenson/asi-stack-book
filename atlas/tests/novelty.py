"""Post-trial analysis of prompt and target overlap. This never alters a grade."""
from collections import Counter
import csv
import json
from pathlib import Path
import re
import sys
import unicodedata


def normalize(text):
    return ' '.join(re.findall(r'[^\W_]+',unicodedata.normalize('NFKC',text).casefold()))


def read(panel):
    for line in panel.read_text().splitlines()[1:]:
        group, query, target = line.split('|')
        yield group, normalize(query), {t.lstrip('/') for t in target.split(' or ')}


def audit(folder, previous, out):
    if not previous:
        raise ValueError('Earlier development panels required')
    known = set()
    targets = set()
    for path in previous:
        for group, query, expected in read(path):
            known.add(query)
            if group not in ('limit','ambiguous'):
                targets.update(expected)
    pages = {k.partition('#')[0] for k in targets}
    active = list(read(folder/'blind/panel.psv'))
    cases = json.loads((folder/'latest.json').read_bytes())['rows']
    decision = json.loads((folder/'decision.json').read_bytes())['results']
    if [q for _,q,_ in active] != [normalize(r['q']) for r in cases]:
        raise ValueError('Wrong inputs for audit')
    emit = csv.writer(out)
    emit.writerow(['client','prompt','target','cases','literal','accepted'])
    for key in ('browser','cli','tool'):
        counts = Counter()
        hits = Counter()
        agreed = Counter()
        for i, ((group, query, wanted), result) in enumerate(zip(active, cases, strict=True),1):
            kind = group
            if group not in ('limit','ambiguous'):
                if wanted & targets:
                    kind = 'known address'
                elif any(t.partition('#')[0] in pages for t in wanted):
                    kind = 'known page only'
                else:
                    kind = 'new page'
            cell = ('repeated' if query in known else 'unseen', kind)
            counts[cell] += 1
            if kind not in ('limit','ambiguous'):
                hits[cell] += any(fragment in u for fragment in wanted for u in result[key]['links'][:2])
            agreed[cell] += i not in decision[key]['miss']
        for cell, size in sorted(counts.items()):
            emit.writerow([key,*cell,size,hits.get(cell,''),agreed[cell]])


if __name__ == '__main__':
    trial, *retired = map(Path, sys.argv[1:])
    audit(trial, retired, sys.stdout)
