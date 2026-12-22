"""Replay a second-slot proposal on retired, chronological panels only.

Usage: python atlas/tests/ranking_transfer.py SITE RETIRED.json CHANGES.json

Input is a list of answerable cases in panel order. Each has panel, row, q and
target (relative URL fragments, alternatives separated by ' or '). Only the
last seven panels are tested. Earlier labels inform each fold. The underlying
resolver may have seen all of them. Outputs contain addresses and row numbers,
never the questions. No proposed ranking is installed or served.
"""
import collections
import json
from pathlib import Path
import runpy
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lexicon


def labels(text):
    return {v.strip('/').removesuffix('--worked') for v in text.split(' or ') if '#' in v}


def fit(rows, public):
    support = collections.defaultdict(set)
    freq = collections.Counter()
    for row in rows:
        targets = labels(row['target'])
        if not targets:
            continue
        tokens = {w for w in lexicon.terms(row['q']) if len(w) > 1}
        freq.update(tokens)
        for token in tokens & public:
            for target in targets:
                support[token, target].add(row['panel'])
    return {(token, target): len(panels) / freq[token]
            for (token, target), panels in support.items() if len(panels) >= 2}


def propose(query, links, expand, weights):
    if len(links) < 3:
        return None
    terms = list(dict.fromkeys(lexicon.terms(query)))[:12]
    scores = []
    for url in links:
        destinations = labels(url) | labels(expand(url))
        votes = [max((weights.get((t, k), 0) for k in destinations), default=0) for t in terms]
        scores.append((sum(votes), sum(v > 0 for v in votes)))
    best, second = sorted(range(len(scores)), key=scores.__getitem__, reverse=True)[:2]
    if best < 2 or scores[best][1] < 2 or scores[best][0] - scores[second][0] < .75:
        return None
    return links[best]


def run(site, rows):
    def read(p):
        return json.loads(p.read_bytes())

    root = site / 'explore'
    reader = runpy.run_path(str(root / 'lookup.py'))['Reader'](str(site))
    guides = {'/explore/guides/'+p.stem+'/': [s['url'] for s in read(p)['sources']]
              for p in (root / 'guides').glob('*.json')}
    public = {w for p in (root / 'terms').glob('*.json') for w in read(p)['entries']}

    def expand(url):
        page, _, n = url.partition('#reading-')
        return guides[page][int(n)-1] if n and page in guides else url

    panels = list(dict.fromkeys(r['panel'] for r in rows))
    if len(panels) < 9:
        raise ValueError('Need at least two earlier panels and seven evaluation panels')
    changes = []
    for panel in panels[-7:]:
        earlier = set(panels[:panels.index(panel)])
        weights = fit((r for r in rows if r['panel'] in earlier), public)
        cases = [r for r in rows if r['panel'] == panel]
        if len(cases) != 120:
            raise ValueError('Expected 120 answerable cases in '+panel)
        for x in cases:
            ranked, _ = reader.search(x['q'])
            links = [row[2] for row in ranked[:10]]
            replacement = propose(x['q'], links, expand, weights)
            if not replacement:
                continue

            def hit(group):
                return any(part.strip('/') in dest for u in group for dest in (u, expand(u))
                           for part in x['target'].split(' or '))

            before, after = hit(links[:2]), hit([links[0], replacement])
            changes.append(dict(panel=panel, row=x['row'], original=links[:2],
                                replacement=replacement, address_delta=int(after)-int(before)))
    return changes


if __name__ == '__main__':
    site, source, output = map(Path, sys.argv[1:])
    changes = run(site, json.loads(source.read_bytes()))
    with output.open('x') as f:
        json.dump(changes, f, indent=2)
    print('840 retired requests. Address changes', collections.Counter(r['address_delta'] for r in changes))
