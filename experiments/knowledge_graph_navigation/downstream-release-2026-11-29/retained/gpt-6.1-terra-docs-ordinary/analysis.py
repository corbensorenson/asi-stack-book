import json
import math
import sys

ARMS = ('direct', 'gateway')


def summarize(rows):
    calls = [c for row in rows for c in row['calls']]
    verified = sum(c.get('observed_digest') is not None and c['observed_digest'] == c['expected_digest'] for c in calls)
    false = sum(c.get('observed_digest') is not None and c['observed_digest'] != c['expected_digest'] for c in calls)
    held = sum(c.get('observed_digest') is None for c in calls)
    result = {'calls': len(calls), 'verified': verified, 'false_closures': false, 'held': held}
    for field in ('requests', 'http_bytes'):
        values = [row.get(field) for row in rows]
        result[field] = sum(values) if all(v is not None for v in values) else None
    times = [c.get('decision_ms') for c in calls]
    result['p95_ms'] = sorted(times)[math.ceil(.95 * len(times)) - 1] if times and all(t is not None for t in times) else None
    return result


def analyze(path):
    groups = {}
    with open(path, encoding='utf-8') as source:
        for line in source:
            if not line.strip():
                continue
            row = json.loads(line)
            stratum, pair, arm = row['stratum'], row['pair'], row['arm']
            if arm not in ARMS:
                raise ValueError('unknown arm')
            arms = groups.setdefault(stratum, {}).setdefault(pair, {})
            if arm in arms:
                raise ValueError('duplicate burst arm')
            ids = [c['id'] for c in row['calls']]
            if len(ids) != len(set(ids)):
                raise ValueError('duplicate caller')
            arms[arm] = row
    result = {}
    for stratum, pairs in groups.items():
        for arms in pairs.values():
            if set(arms) != set(ARMS):
                raise ValueError('unmatched burst')
            a, b = (arms[arm] for arm in ARMS)
            if a['lineage'] != b['lineage'] or {c['id'] for c in a['calls']} != {c['id'] for c in b['calls']}:
                raise ValueError('unmatched burst or callers')
        metrics = {arm: summarize([p[arm] for p in pairs.values()]) for arm in ARMS}
        def eligible(candidate, other):
            x, y = metrics[candidate], metrics[other]
            if x['false_closures'] or y['false_closures']:
                return False
            if any(summarize([p[candidate]])['verified'] < summarize([p[other]])['verified'] for p in pairs.values()):
                return False
            if any(x[k] is None or y[k] is None for k in ('requests', 'http_bytes', 'p95_ms')):
                return False
            return (x['requests'] <= y['requests'] and x['http_bytes'] <= y['http_bytes']
                    and (x['requests'] < y['requests'] or x['http_bytes'] < y['http_bytes'])
                    and x['p95_ms'] <= y['p95_ms'] + 3)
        decision = next((arm for arm, other in (('gateway', 'direct'), ('direct', 'gateway')) if eligible(arm, other)), 'unresolved')
        result[stratum] = {'decision': decision, 'arms': metrics}
    return {'strata': result}


if __name__ == '__main__':
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: analysis.py TRACE.jsonl')
        print(json.dumps(analyze(sys.argv[1]), allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        sys.exit(1)
