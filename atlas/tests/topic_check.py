"""Development-only ablation of the second reading. Never score fresh prompts here.

Run with an unpacked site, then the six retired panel paths used by fit_topics.
Editorial cues were written after seeing these panels. A contained section is
only an optimistic proxy. Neither URL count is a judgment of actual relevance.
"""
import json
from pathlib import Path
import runpy
import sys

import fit_topics


def coverage(links, guides, wanted):
    expanded = links + [source for url in links for source in guides.get(url.partition("#")[0], ())]
    return [int(any(key in url for key in wanted for url in destinations))
            for destinations in (links, expanded)]


def compare(site, paths):
    prior = fit_topics.build(paths)
    reader = runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))
    index = reader.get('explore/seek.json')
    vectors=dict(index['prior']['common'])
    for i in range(index['termBuckets']):
        for term, values in reader.get(f'explore/terms/{i:02x}.json')['topics'].items():
            if term in vectors:raise ValueError('Duplicate word vector')
            vectors[term]=values
    if json.loads(json.dumps(prior)) != dict(domains=index['prior']['domains'],weights=vectors):
        raise ValueError('Refit disagrees with shipped weights')
    guides = {'/explore/guides/'+f.stem+'/':[r['url'] for r in json.loads(f.read_bytes())['sources']]
              for f in (site/'explore/guides').glob('*.json')}
    groups = [fit_topics.questions(path) for path in paths]
    print('panel direct_without included_without direct_with included_with')
    for i, path in enumerate(paths):
        held_out = fit_topics.fit(groups[:i]+groups[i+1:])
        counts = [0]*4
        for line in path.read_text().splitlines()[1:]:
            group, query, wanted = line.split('|')
            if group in ('limit', 'ambiguous'):
                continue
            flags = []
            for weights in ({}, held_out):
                index['prior']['weights'] = weights
                rows, _ = reader.search(query)
                flags.extend(coverage([r[2] for r in rows[:2]], guides, wanted.split(' or ')))
            counts = [x+y for x,y in zip(counts, flags, strict=True)]
        print(i+1, *counts)


if __name__ == '__main__':
    root, *files = map(Path,sys.argv[1:])
    compare(root, files)
