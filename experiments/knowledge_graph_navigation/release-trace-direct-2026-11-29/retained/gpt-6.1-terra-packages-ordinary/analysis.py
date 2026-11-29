import json
import math
import sys
from collections import defaultdict

ARMS = ('direct', 'gateway')

def run(path):
    pairs = {}
    with open(path, encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            key = (row['stratum'], row['pair'])
            arm = row['arm']
            if arm not in ARMS or arm in pairs.setdefault(key, {}):
                raise ValueError('invalid or duplicate burst arm')
            ids = [c['id'] for c in row['calls']]
            if len(ids) != len(set(ids)):
                raise ValueError('duplicate caller')
            pairs[key][arm] = row
    grouped = defaultdict(list)
    for (stratum, pair), arms in pairs.items():
        if set(arms) != set(ARMS):
            raise ValueError('unmatched burst')
        d, g = (arms[a] for a in ARMS)
        if d['lineage'] != g['lineage'] or {c['id'] for c in d['calls']} != {c['id'] for c in g['calls']}:
            raise ValueError('unmatched lineage or callers')
        grouped[stratum].append(arms)
    result = {}
    for stratum, bursts in grouped.items():
        stats = {}
        pair_verified = {a: [] for a in ARMS}
        for arm in ARMS:
            rows = [b[arm] for b in bursts]
            calls = [c for row in rows for c in row['calls']]
            def verified(c):
                return c['observed_digest'] is not None and c['observed_digest'] == c['expected_digest']
            for row in rows:
                pair_verified[arm].append(sum(verified(c) for c in row['calls']))
            def total(field):
                values = [row.get(field) for row in rows]
                return sum(values) if all(v is not None for v in values) else None
            times = [c.get('decision_ms') for c in calls]
            p95 = sorted(times)[math.ceil(.95 * len(times)) - 1] if times and all(t is not None for t in times) else None
            stats[arm] = {'calls': len(calls), 'verified': sum(verified(c) for c in calls),
                          'false_closures': sum(c['observed_digest'] is not None and not verified(c) for c in calls),
                          'held': sum(c['observed_digest'] is None for c in calls),
                          'requests': total('requests'), 'http_bytes': total('http_bytes'), 'p95_ms': p95}
        def qualifies(candidate, other):
            x, y = stats[candidate], stats[other]
            if any(stats[a]['false_closures'] for a in ARMS):
                return False
            if not all(i >= j for i, j in zip(pair_verified[candidate], pair_verified[other])):
                return False
            if any(x[k] is None or y[k] is None for k in ('requests', 'http_bytes', 'p95_ms')):
                return False
            return (x['requests'] <= y['requests'] and x['http_bytes'] <= y['http_bytes']
                    and (x['requests'] < y['requests'] or x['http_bytes'] < y['http_bytes'])
                    and x['p95_ms'] <= y['p95_ms'] + 3)
        decision = next((a for a, b in (('gateway', 'direct'), ('direct', 'gateway')) if qualifies(a, b)), 'unresolved')
        result[stratum] = {'decision': decision, 'arms': stats}
    return {'strata': result}

if __name__ == '__main__':
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: analysis.py TRACE.jsonl')
        print(json.dumps(run(sys.argv[1]), allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
