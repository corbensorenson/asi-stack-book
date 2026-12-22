"""Rebuild the second-result weights from pinned, retired questions, offline.

No live query, individual contribution or phrase enters the book. Retain a
word only when it occurs in multiple public sections and multiple panels.
"""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import math
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import lexicon


def read(path):
    return json.loads(path.read_bytes())


def vocabulary(site):
    sections = Counter()
    for f in (site / 'agent/sections').rglob('*.json'):
        sections.update(set(re.findall('[a-z0-9]{2,}', read(f)['text'].lower())))
    terms = {w for f in (site / 'explore/terms').glob('*.json') for w in read(f)['entries']}
    return {w for w, n in sections.items() if n >= 2 and lexicon.stem(w) in terms}


def fit(site, rows):
    if set(Counter(x['panel'] for x in rows).values()) != {120}:
        raise ValueError('Each retired set must have 120 answerable questions')
    public = vocabulary(site)
    keys = {r[2].lstrip('/'): r[0] for f in (site / 'explore/landing').glob('*.json')
            for r in read(f)['rows'] if r[3] in ('Passage', 'Activity', 'Essay')}
    examples = []
    counts, panels = Counter(), defaultdict(set)
    for row in rows:
        cues = list(dict.fromkeys(lexicon.terms(row['q'])))[:12]
        words = sorted(w for w in public.intersection(re.findall('[a-z0-9]{2,}', row['q'].lower()))
                       if lexicon.stem(w) in cues)
        labels = {keys[u] for url in row['target'].split(' or ')
                  if (u := url.lstrip('/').removesuffix('--worked')) in keys}
        counts.update(words)
        for w in words:
            panels[w].add(row['panel'])
        examples.append((row['panel'], words, labels))
    idf = {w: math.log((len(rows)+1)/(n+1)) for w,n in counts.items() if len(panels[w]) >= 2}
    votes = defaultdict(dict)
    for panel, words, labels in examples:
        eligible = [w for w in words if w in idf]
        norm = math.sqrt(sum(idf[w]**2 for w in eligible))
        for key in labels:
            for w in eligible:
                group = votes[key, w]
                group[panel] = max(group.get(panel, 0), idf[w]/norm)
    weights = defaultdict(dict)
    for (key, word), group in sorted(votes.items()):
        if len(group) >= 2:
            # At most one vote per panel. Popular destinations cannot collect
            # unlimited support just by appearing in more questions.
            strongest = sorted(group.values(), reverse=True)[:3]
            weights[key][word] = round(64 * idf[word] * sum(strongest))
    digest = hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(',', ':')).encode())
    return dict(digest=digest.hexdigest(), panels=len(rows)//120,
                norms={w:round(8*v) for w,v in sorted(idf.items())}, weights=dict(weights))


if __name__ == '__main__':
    site, path = map(Path, sys.argv[1:])
    result = fit(site, read(path))
    assert result == read(ROOT / 'neighbors.json')
    print(result['panels'], 'retired panels,', len(result['weights']), 'destination profiles reproduced')
