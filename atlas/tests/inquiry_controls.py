"""Development contrasts for ambiguous terms and missing measurements.

Run with SITE OUTPUT, then pass OUTPUT to measurement.cjs on loopback.
The cross-product varies the preamble independently of the requested quantity.
"""
import itertools
import json
from pathlib import Path
import runpy
import sys


def verify(site, output):
    reader = runpy.run_path(str(site / 'explore/lookup.py'))['Reader'](str(site))
    cases = []

    def check(q, required, forbidden=(), choice=False):
        links, note = reader.search(q)
        lower = note.lower()
        assert all(w in lower for w in required), (q, note)
        assert not any(w in lower for w in forbidden), (q, note)
        if choice:
            assert '?' in note and len({r[2] for r in links}) >= 2, (q, note)
        else:
            assert note.startswith('No '), (q, note)
        cases.append(dict(q=q, links=[r[2] for r in links[:2]], note=note, scope='question'))

    metrics = [
        ('peak GPU memory', 'memory'),
        ('p99 latency', 'latency'),
        ('cloud bill', 'bill'),
        ('throughput', 'throughput'),
        ('battery drain', 'energy'),
    ]
    for (given, _), (wanted, term) in itertools.permutations(metrics, 2):
        q = f'We recorded the {given}. What was the measured {wanted} on our server?'
        check(q, ['runtime', term])
    for q, words, excluded in [
        ('What p99 latency did the laptop achieve with twenty concurrent users?',
         ['runtime', 'latency'], ['throughput']),
        ('What was the production throughput with two hundred clients?',
         ['runtime', 'concurrency', 'requests'], []),
        ('How many production CPU seconds did the service use?',
         ['runtime', 'device seconds'], []),
        ('Did trained operators take over unaided after losing the tool?',
         ['participant', 'unaided'], []),
        ('How quickly did participants notice a mistake?',
         ['participant', 'timings'], ['errors avoided']),
        ('Do redundant alarms always catch failures?',
         ['universal', 'blind spot'], []),
        ('Is a shared fee always minimized by the cheapest individual plan?',
         ['universal', 'batch'], []),
        ('Would removing the training data always remove the influence in derived models?',
         ['universal', 'copies', 'influence'], []),
    ]:
        check(q, words, excluded)
    for q, words in [
        ('When should I stop raising the budget?', ['reviewer', 'compute']),
        ('Does a different order change the result?', ['curriculum', 'plan']),
        ('What would a higher coverage mean?', ['retrieved', 'human']),
        ('Which baseline should we use?', ['starting score', 'single model']),
        ('What is the cost?', ['batch', 'retries']),
        ('Which state should I keep?', ['optimizer', 'rights']),
        ('What about the route?', ['shortest', 'experts']),
        ('Which reader should I choose?', ['edition', 'retrieval', 'recurrent model']),
    ]:
        check(q, words, choice=True)
    assert len(cases) == len({r['q'] for r in cases}) == 36
    output.write_text(json.dumps(cases))
    print('20 ordered metric pairs, 8 evidence boundaries and 8 choices checked.')


if __name__ == '__main__':
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
