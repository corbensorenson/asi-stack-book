"""Recover aggregate support from retired panels without retaining any questions."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import lexicon


def fit(site, rows):
    terms = site / 'explore/terms'
    public = {w for f in terms.glob('*.json') for w in json.loads(f.read_bytes())['entries']}
    keys = {r[2].strip('/'): r[0] for f in (terms.parent / 'landing').glob('*.json')
            for r in json.loads(f.read_bytes())['rows'] if r[3] == 'Passage'}
    panels = defaultdict(set)
    words, sections = Counter(), Counter()
    for row in rows:
        cues = set(list(dict.fromkeys(lexicon.terms(row['q'])))[:12]) & public
        targets = {keys[url] for item in row['target'].split(' or ')
                   if (url := item.strip('/').removesuffix('--worked')) in keys}
        words.update(cues)
        sections.update(targets)
        for key in targets:
            for word in cues:
                panels[key, word].add(row['panel'])
    weights = defaultdict(dict)
    for (key, word), group in sorted(panels.items()):
        if len(group) >= 2:
            # Discount both common terms and destinations named in many requests.
            weights[key][word] = sum(min(63, round(64 * len(group) / (n + 1)))
                                     for n in (words[word], sections[key]))
    return dict(weights)


if __name__ == '__main__':
    site, data = map(Path, sys.argv[1:])
    rows = json.loads(data.read_bytes())
    if set(Counter(r['panel'] for r in rows).values()) != {120}:
        raise ValueError('Expected only the 120 answerable questions from each panel')
    stored = json.loads((ROOT / 'support.json').read_bytes())
    assert stored['panels'] * 120 == len(rows)
    assert fit(site, rows) == stored['weights']
    print(len(rows), 'retired requests reproduced the passage weights')
