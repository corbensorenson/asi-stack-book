#!/usr/bin/env python3
import json
import math
import sys
from collections import defaultdict


def analyze(path):
    pairs = defaultdict(dict)
    with open(path, encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            key = (row['stratum'], row['pair'])
            arm = row['arm']
            if arm not in ('direct', 'gateway') or arm in pairs[key]:
                raise ValueError('invalid or duplicate arm')
            ids = [call['id'] for call in row['calls']]
            if len(ids) != len(set(ids)):
                raise ValueError('duplicate caller')
            pairs[key][arm] = row
    strata = defaultdict(list)
    for (stratum, _), pair in pairs.items():
        if set(pair) != {'direct', 'gateway'}:
            raise ValueError('unmatched burst')
        direct, gateway = pair['direct'], pair['gateway']
        if direct['lineage'] != gateway['lineage']:
            raise ValueError('unmatched lineage')
        if {c['id'] for c in direct['calls']} != {c['id'] for c in gateway['calls']}:
            raise ValueError('unmatched callers')
        strata[stratum].append(pair)

    results = {}
    for stratum, bursts in strata.items():
        arms = {}
        paired = []
        for pair in bursts:
            paired.append({arm: sum(c['observed_digest'] is not None and c['observed_digest'] == c['expected_digest'] for c in pair[arm]['calls']) for arm in ('direct', 'gateway')})
        for arm in ('direct', 'gateway'):
            rows = [pair[arm] for pair in bursts]
            calls = [c for row in rows for c in row['calls']]
            times = sorted(c['decision_ms'] for c in calls)
            work = {field: None if any(row[field] is None for row in rows) else sum(row[field] for row in rows) for field in ('requests', 'http_bytes')}
            arms[arm] = {
                'calls': len(calls),
                'verified': sum(c['observed_digest'] is not None and c['observed_digest'] == c['expected_digest'] for c in calls),
                'false_closures': sum(c['observed_digest'] is not None and c['observed_digest'] != c['expected_digest'] for c in calls),
                'held': sum(c['observed_digest'] is None for c in calls),
                **work,
                'p95_ms': times[math.ceil(.95 * len(times)) - 1] if times else None,
            }
        def qualifies(candidate, other):
            a, b = arms[candidate], arms[other]
            if a['false_closures'] or b['false_closures'] or a['p95_ms'] is None or b['p95_ms'] is None:
                return False
            if not all(p[candidate] >= p[other] for p in paired):
                return False
            if any(a[k] is None or b[k] is None for k in ('requests', 'http_bytes')):
                return False
            return (all(a[k] <= b[k] for k in ('requests', 'http_bytes'))
                    and any(a[k] < b[k] for k in ('requests', 'http_bytes'))
                    and a['p95_ms'] <= b['p95_ms'] + 3)
        decision = next((a for a, b in (('direct', 'gateway'), ('gateway', 'direct')) if qualifies(a, b)), 'unresolved')
        results[stratum] = {'decision': decision, 'arms': arms}
    return {'strata': results}


if __name__ == '__main__':
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: analysis.py TRACE.jsonl')
        print(json.dumps(analyze(sys.argv[1]), allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError, json.JSONDecodeError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        sys.exit(1)
