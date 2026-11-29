import json
import math
import sys
from collections import defaultdict


def run(path):
    pairs = {}
    with open(path, encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            key = row['pair']
            arm = row['arm']
            if arm not in ('direct', 'gateway') or arm in pairs.setdefault(key, {}):
                raise ValueError('invalid or duplicate burst arm')
            pairs[key][arm] = row
    if not pairs:
        raise ValueError('empty trace')
    strata = defaultdict(list)
    for pair in pairs.values():
        if set(pair) != {'direct', 'gateway'}:
            raise ValueError('unmatched burst')
        d, g = pair['direct'], pair['gateway']
        if d['stratum'] != g['stratum'] or d['lineage'] != g['lineage']:
            raise ValueError('mismatched burst')
        callers = []
        for row in (d, g):
            ids = {}
            for call in row['calls']:
                cid = call['id']
                if cid in ids:
                    raise ValueError('duplicate caller')
                ids[cid] = call['expected_digest']
            callers.append(ids)
        if callers[0] != callers[1]:
            raise ValueError('unmatched callers or expected digests')
        strata[d['stratum']].append(pair)

    results = {}
    for stratum, bursts in strata.items():
        summaries = {}
        verified_by_pair = {}
        for arm in ('direct', 'gateway'):
            rows = [p[arm] for p in bursts]
            calls = [c for r in rows for c in r['calls']]
            def verified(c):
                return c['observed_digest'] is not None and c['observed_digest'] == c['expected_digest']
            verified_by_pair[arm] = [sum(verified(c) for c in r['calls']) for r in rows]
            times = [c.get('decision_ms') for c in calls]
            def total(field):
                vals = [r.get(field) for r in rows]
                return None if any(v is None for v in vals) else sum(vals)
            p95 = None if not times or any(t is None for t in times) else sorted(times)[math.ceil(.95 * len(times)) - 1]
            summaries[arm] = {
                'calls': len(calls), 'verified': sum(verified(c) for c in calls),
                'false_closures': sum(c['observed_digest'] is not None and not verified(c) for c in calls),
                'held': sum(c['observed_digest'] is None for c in calls),
                'requests': total('requests'), 'http_bytes': total('http_bytes'), 'p95_ms': p95,
            }
        def eligible(a, b):
            x, y = summaries[a], summaries[b]
            if x['false_closures'] or y['false_closures']:
                return False
            if any(i < j for i, j in zip(verified_by_pair[a], verified_by_pair[b])):
                return False
            if any(x[k] is None or y[k] is None for k in ('requests', 'http_bytes', 'p95_ms')):
                return False
            return (x['requests'] <= y['requests'] and x['http_bytes'] <= y['http_bytes']
                    and (x['requests'] < y['requests'] or x['http_bytes'] < y['http_bytes'])
                    and x['p95_ms'] <= y['p95_ms'] + 3)
        decision = next((a for a, b in (('direct', 'gateway'), ('gateway', 'direct')) if eligible(a, b)), 'unresolved')
        results[stratum] = {'decision': decision, 'arms': summaries}
    return {'strata': results}


if __name__ == '__main__':
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: analysis.py TRACE.jsonl')
        print(json.dumps(run(sys.argv[1]), allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        sys.exit(1)
