"""Separate second-link gains on seen sections from transfer to new ones.

Run on private retired inputs only. The aggregate is a retrieval diagnostic.
An exact target can still fail a reader's task. An equivalent passage can pass.
"""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
import runpy
import sys


def read(path):
    return json.loads(path.read_bytes())


def addresses(target):
    return {s.lstrip('/') for s in target.split(' or ') if s}


def audit(site, fit, cases, replay):
    model = read(Path(__file__).resolve().parents[1]/'neighbors.json')
    digest = hashlib.sha256(json.dumps(fit, sort_keys=True, separators=(',', ':')).encode())
    if model['digest'] != digest.hexdigest():
        raise ValueError('Wrong retired fit set')
    seen = set().union(*(addresses(r['target']) for r in fit))
    pages = {url.partition('#')[0] for url in seen}
    trained = {r['panel'] for r in fit}
    counts = Counter(r['panel'] for r in cases if r['group'] not in ('fixed','ambiguous','limit'))
    test = {p for p, n in counts.items() if n == 120} - trained
    if not test:
        raise ValueError('No comparison panels')
    guides = {'/explore/guides/'+f.stem+'/': [s['url'] for s in read(f)['sources']]
              for f in (site/'explore/guides').glob('*.json')}

    client = runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))

    def landings(links):
        for url in links:
            yield url.lstrip('/')
            path, _, tag = url.partition('#reading-')
            if path in guides and tag.isdecimal() and int(tag) > 0:
                yield guides[path][int(tag)-1].lstrip('/')

    result = defaultdict(Counter)
    for a, b in zip(cases, replay, strict=True):
        if a['q'] != b['q'] or a['links'][:1] != b['links'][:1] or a['note'] != b['note']:
            raise ValueError('Inputs, notices or first results differ')
        if a['panel'] not in test or a['group'] in ('fixed','ambiguous','limit'):
            continue
        targets = addresses(a['target'])
        if targets & seen:
            kind = 'known section'
        elif any(url.partition('#')[0] in pages for url in targets):
            kind = 'known page only'
        else:
            kind = 'new page'
        rows, notice = client.search(a['q'])
        menu = [item[2] for item in rows[:10]]
        if menu[:2] != b['links'] or notice != b['note']:
            raise ValueError('Replay disagrees with local client')
        before, after = (bool(targets.intersection(landings(r['links']))) for r in (a,b))
        available = bool(targets.intersection(landings(menu)))
        result[kind].update(cases=1, before=int(before), after=int(after),
                            available=int(available), changed=int(a['links'] != b['links']),
                            gained=int(after and not before), lost=int(before and not after))
    return {k:dict(v) for k,v in result.items()}


if __name__ == '__main__':
    root, training, before, after = map(Path, sys.argv[1:])
    print(json.dumps(audit(root, read(training), read(before), read(after)), sort_keys=True))
