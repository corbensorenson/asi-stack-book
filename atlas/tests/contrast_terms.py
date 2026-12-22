"""Unbounded lexical control for retired clarification and specificity tests.

Use the entire published section text, without topic routing, guide promotion
or posting caps. Compare against the author's literal sections. Return ranks
only, so diagnostic output contains neither private wording nor section text.
"""
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import sys
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lexicon import terms


def section_key(url):
    link = urlsplit(url)
    return link.path.split('/asi-stack-book/')[-1].lstrip('/') + '#' + link.fragment.removesuffix('--worked')


def ranker(site):
    sources = {section_key(row[2]) for file in (site/'explore/landing').glob('*.json')
               for row in json.loads(file.read_bytes())['rows'] if row[3] == 'Passage'}
    corpus = {}
    for file in (site/'agent/sections').rglob('*.json'):
        doc = json.loads(file.read_bytes())
        key = section_key(doc['url'])
        if key in sources:
            if key in corpus:
                raise ValueError('Multiple public sections at ' + key)
            corpus[key] = Counter(terms(doc['text']))
    if not corpus or sources != corpus.keys():
        raise ValueError('Incomplete public section inventory')
    # BM25 over the same content words as the search index. Each distinct
    # query word contributes once. Resolve ties by URL for portability.
    lengths = {key: sum(counts.values()) for key, counts in corpus.items()}
    mean = sum(lengths.values()) / len(lengths)
    df = Counter(w for counts in corpus.values() for w in counts)
    postings = defaultdict(dict)
    for key, counts in corpus.items():
        norm = 1.2 * (0.25 + 0.75 * lengths[key] / mean)
        for word, n in counts.items():
            idf = math.log((len(corpus) + 1) / (df[word] + 0.5))
            postings[word][key] = idf * 2.2 * n / (n + norm)

    def ranks(item):
        targets = [section_key(url) for url in item['sources']]
        if len(set(targets)) != {'control': 1, 'ambiguous': 2}[item['kind']] or not set(targets) <= sources:
            raise ValueError('Expected distinct indexed targets')
        scores = Counter()
        for word in sorted(set(terms(item['q']))):
            scores.update(postings.get(word, {}))
        positions = {key: i for i, key in enumerate(sorted(scores, key=lambda k: (-scores[k], k)), 1)}
        return [positions.get(key) for key in targets]

    return ranks, len(corpus)


def audit(site, requests):
    ranks, count = ranker(site)
    rows = [dict(row=j, kind=r['kind'], ranks=ranks(r)) for j, r in enumerate(requests, 1)]
    for group in ('ambiguous', 'control'):
        group_ranks = [row['ranks'] for row in rows if row['kind'] == group]
        for k in (2, 10, 30, 100, count):
            hits = Counter(sum(rank is not None and rank <= k for rank in pair) for pair in group_ranks)
            print(group, k, 'targets reached per question', dict(sorted(hits.items())))
    return rows


if __name__ == '__main__':
    site, source, output = map(Path, sys.argv[1:])
    rows = audit(site, json.loads(source.read_bytes()))
    with output.open('x') as out:
        json.dump(rows, out, indent=2)
