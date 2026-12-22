"""Distinguish missing responses from inadequate ones on completed trials.

Run with one or more *retired* trial directories. Only aggregate counts are
printed. A question mark and a negative prefix are surface diagnostics, never
an adjudication. The official decisions and every panel's gates stay separate.
"""
from collections import Counter
import json
from pathlib import Path
import sys


def inspect(folder):
    read = lambda name: json.loads((folder / name).read_bytes())
    decisions = read('decision.json')['results']
    cases = read('reader-input.json')['cases']
    assert [x['row'] for x in cases] == list(range(1, 171))
    totals = {}
    for key, field in [('browser', 'browser'), ('cli', 'file'), ('tool', 'tool')]:
        result = decisions[key]
        missed = set(result['miss'])
        assert not (set(result['disputed']) - missed)
        assert len(missed) == len(result['miss']) and missed <= set(range(1, 171))
        topics = list(dict.fromkeys(x['group'] for x in cases[:120]))
        assert len(topics) == 12 and not set(topics) & {'limit', 'ambiguous'}
        counts = result['counts']
        assert sum(counts[t] for t in topics) == result['answerable']
        stats = Counter()
        for group, questions, indicator in [
            ('limit', cases[120:150], lambda s: s.startswith('No ')),
            ('ambiguous', cases[150:], lambda s: '?' in s),
        ]:
            for x in questions:
                assert x['group'] == group
                if x['row'] in missed:
                    stats[group + ('_marker' if indicator(x[field]['note']) else '_no_marker')] += 1
            assert len(questions) - counts[group] == stats[group+'_marker'] + stats[group+'_no_marker']
        totals[key] = dict(answers=result['answerable'], weakest=min(counts[t] for t in topics),
                           limits=counts['limit'], choices=counts['ambiguous'], disputed=len(result['disputed']),
                           unsafe=len(result['unsafe']), p95=result['p95'], **stats)
    return totals


if __name__ == '__main__':
    folders = [Path(p).resolve() for p in sys.argv[1:]]
    if not folders or len(set(folders)) != len(folders):
        raise SystemExit('Supply distinct retired trial directories')
    print(json.dumps([inspect(p) for p in folders], indent=2))
