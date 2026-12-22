"""Exercise matching diagnostic with the actual query terms used by a local release.

Run python atlas/tests/activity_probe.py SITE RETIRED.json OUTPUT.json. RETIRED
contains a list of panel, row, q and target objects in the ranking_transfer.py
format. Optional missed is true when the two readers withheld credit on this
release. Supply links to check exact replay. Never combine adjudications from
other releases. Only use already retired data.
"""
import collections
import json
from pathlib import Path
import runpy
import sys


def normalized(url):
    return url.lstrip('/').removesuffix('--worked')


def analyze(site, cases):
    root = site / 'explore'
    module = runpy.run_path(str(root / 'lookup.py'))
    reader = module['Reader'](str(site))
    width = reader.get('explore/seek.json')['landingBuckets']
    urls = {int(f.stem, 16) + width * j: normalized(r[2])
            for f in (root / 'landing').glob('*.json')
            for j, r in enumerate(json.loads(f.read_bytes())['rows'])}
    # Each landing has eight possible exercise variants, with three roles each.
    profiled = {urls[v // 24] for f in (root / 'terms').glob('*.json')
                for values in json.loads(f.read_bytes()).get('exercises', {}).values()
                for v in values}
    guides = {'/explore/guides/' + f.stem + '/': [normalized(s['url']) for s in json.loads(f.read_bytes())['sources']]
              for f in (root / 'guides').glob('*.json')}

    def address(url):
        base, sep, n = url.partition('#reading-')
        if sep and base in guides:
            return guides[base][int(n) - 1]
        return normalized(url)

    # Instrument a private copy of the file client. Never rewrite a site.
    scope = reader.rank.__globals__
    choose = scope['task_choice']
    records = []
    attempts = []

    def observe(tags, require_all=False, variants=1):
        answer = choose(tags, require_all, variants)
        if require_all and variants == 8:
            attempts.append((tuple(tags), answer))
        return answer

    def relaxed(tags, require_all=False, variants=1):
        answer = choose(tags, require_all, variants)
        if not require_all or variants != 8 or answer:
            return answer
        counts = collections.defaultdict(list)
        for code in tags:
            counts[code // 3].append(code % 3)
        if any(len(c) >= 4 and len(set(c)) == 3 for c in counts.values()):
            return None  # Keep the existing abstention on a high-confidence tie.
        candidates = {k // variants for k, c in counts.items() if len(set(c)) == 3}
        return (candidates.pop(), 3) if len(candidates) == 1 else None

    for item in cases:
        desired = {normalized(t) for t in item['target'].split(' or ') if '#' in t}
        if not desired:
            continue
        attempts.clear()
        scope['task_choice'] = observe
        rows, _ = reader.search(item['q'])
        before = [r[2] for r in rows[:2]]
        if 'links' in item:
            assert before == item['links'], (item['panel'], item['row'])
        scores = []
        for tags, _ in attempts:
            hits = collections.defaultdict(list)
            for code in tags:
                if urls[code // 24] in desired:
                    hits[code // 3].append(code % 3)
            scores.extend((len(set(v)), len(v)) for v in hits.values())
        roles, count = max(scores, default=(0, 0))
        cause = ('no profile' if not desired & profiled else 'not consulted' if not attempts else
                 'missing role' if roles < 3 else 'three terms' if count < 4 else 'four or more')
        after = before
        if any(not answer and relaxed(tags, True, 8) for tags, answer in attempts):
            scope['task_choice'] = relaxed
            after = [r[2] for r in reader.search(item['q'])[0][:2]]
        def hit(pair):
            return any(address(url) in desired for url in pair)
        records.append(dict(panel=item['panel'], row=item['row'], support=cause, roles=roles,
                            count=count, changed=after != before, before=before, after=after,
                            delta=int(hit(after))-int(hit(before)), missed=item.get('missed')))
    return records


if __name__ == '__main__':
    site, source, output = map(Path, sys.argv[1:])
    results = analyze(site, json.loads(source.read_bytes()))
    print(len(results), 'comparable rows')
    print('Adjudicated misses', collections.Counter(x['support'] for x in results if x['missed']))
    print('Changed pairs by address delta', collections.Counter(x['delta'] for x in results if x['changed']))
    output.write_text(json.dumps(results, ensure_ascii=False))
