#!/usr/bin/env python3
import json
import math
import sys
from collections import defaultdict

ARMS = ('direct', 'gateway')

def replay(path):
    groups = defaultdict(dict)
    with open(path, encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            key = (row['stratum'], row['pair'])
            arm = row['arm']
            if arm not in ARMS or arm in groups[key]:
                raise ValueError('invalid or duplicate burst arm')
            groups[key][arm] = row
    if not groups:
        raise ValueError('empty trace')
    strata = defaultdict(list)
    for (stratum, pair), arms in groups.items():
        if set(arms) != set(ARMS):
            raise ValueError(f'unmatched burst: {stratum}/{pair}')
        a, b = (arms[x] for x in ARMS)
        if a['lineage'] != b['lineage']:
            raise ValueError('mismatched lineage')
        ids = []
        for row in (a, b):
            call_ids = [c['id'] for c in row['calls']]
            if len(call_ids) != len(set(call_ids)):
                raise ValueError('duplicate caller')
            ids.append(set(call_ids))
        if ids[0] != ids[1]:
            raise ValueError(f'unmatched callers: {stratum}/{pair}')
        strata[stratum].append(arms)
    output = {}
    for stratum, pairs in strata.items():
        stats = {}
        per_pair = {arm: [] for arm in ARMS}
        for arm in ARMS:
            rows = [pair[arm] for pair in pairs]
            calls = [call for row in rows for call in row['calls']]
            verified = lambda c: c['observed_digest'] is not None and c['observed_digest'] == c['expected_digest']
            for row in rows:
                per_pair[arm].append(sum(verified(c) for c in row['calls']))
            durations = sorted(c['decision_ms'] for c in calls)
            def total(field):
                values = [row.get(field) for row in rows]
                return None if any(v is None for v in values) else sum(values)
            stats[arm] = {
                'calls': len(calls),
                'verified': sum(verified(c) for c in calls),
                'false_closures': sum(c['observed_digest'] is not None and c['observed_digest'] != c['expected_digest'] for c in calls),
                'held': sum(c['observed_digest'] is None for c in calls),
                'requests': total('requests'),
                'http_bytes': total('http_bytes'),
                'p95_ms': durations[math.ceil(.95 * len(durations)) - 1] if durations else None,
            }
        def qualifies(candidate, other):
            c, o = stats[candidate], stats[other]
            if c['false_closures'] or o['false_closures']:
                return False
            if any(x < y for x, y in zip(per_pair[candidate], per_pair[other])):
                return False
            if any(c[k] is None or o[k] is None for k in ('requests', 'http_bytes', 'p95_ms')):
                return False
            return (c['requests'] <= o['requests'] and c['http_bytes'] <= o['http_bytes']
                    and (c['requests'] < o['requests'] or c['http_bytes'] < o['http_bytes'])
                    and c['p95_ms'] <= o['p95_ms'] + 3)
        decision = next((a for a, b in (('direct', 'gateway'), ('gateway', 'direct')) if qualifies(a, b)), 'unresolved')
        output[stratum] = {'decision': decision, 'arms': stats}
    return {'strata': output}

if __name__ == '__main__':
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: analysis.py TRACE.jsonl')
        print(json.dumps(replay(sys.argv[1]), allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError, IndexError) as e:
        print(f'error: {e}', file=sys.stderr)
        sys.exit(1)
