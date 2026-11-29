import json
import math
import sys
from collections import defaultdict


def analyze(path):
    pairs = {}
    with open(path, encoding='utf-8') as f:
        for line in f:
            if not line.strip():
                continue
            row = json.loads(line)
            key = (row['stratum'], row['pair'])
            arm = row['arm']
            if arm not in ('direct', 'gateway') or arm in pairs.setdefault(key, {}):
                raise ValueError('invalid or duplicate burst arm')
            pairs[key][arm] = row
    strata = defaultdict(list)
    for (stratum, pair), arms in pairs.items():
        if set(arms) != {'direct', 'gateway'}:
            raise ValueError(f'unmatched burst: {stratum} {pair}')
        direct, gateway = arms['direct'], arms['gateway']
        if direct['lineage'] != gateway['lineage']:
            raise ValueError('unmatched lineage')
        callers = []
        for row in (direct, gateway):
            mapping = {}
            for call in row['calls']:
                if call['id'] in mapping:
                    raise ValueError('duplicate caller')
                mapping[call['id']] = call
            callers.append(mapping)
        if callers[0].keys() != callers[1].keys():
            raise ValueError('unmatched callers')
        if any(callers[0][i]['expected_digest'] != callers[1][i]['expected_digest'] for i in callers[0]):
            raise ValueError('unmatched caller expectations')
        strata[stratum].append(arms)

    result = {}
    for stratum, bursts in strata.items():
        totals = {}
        per_pair = []
        for arm in ('direct', 'gateway'):
            rows = [b[arm] for b in bursts]
            calls = [c for row in rows for c in row['calls']]
            verified = sum(c.get('observed_digest') is not None and c['observed_digest'] == c['expected_digest'] for c in calls)
            false = sum(c.get('observed_digest') is not None and c['observed_digest'] != c['expected_digest'] for c in calls)
            times = [c.get('decision_ms') for c in calls]
            p95 = sorted(times)[math.ceil(.95 * len(times)) - 1] if times and all(t is not None for t in times) else None
            work = {k: sum(row[k] for row in rows) if all(row.get(k) is not None for row in rows) else None for k in ('requests', 'http_bytes')}
            totals[arm] = {'calls': len(calls), 'verified': verified, 'false_closures': false, 'held': len(calls) - verified - false, **work, 'p95_ms': p95}
        def eligible(candidate, other):
            a, b = totals[candidate], totals[other]
            if a['false_closures'] or b['false_closures']:
                return False
            for burst in bursts:
                def count(arm):
                    return sum(c.get('observed_digest') is not None and c['observed_digest'] == c['expected_digest'] for c in burst[arm]['calls'])
                if count(candidate) < count(other):
                    return False
            if any(a[k] is None or b[k] is None for k in ('requests', 'http_bytes', 'p95_ms')):
                return False
            return (a['requests'] <= b['requests'] and a['http_bytes'] <= b['http_bytes']
                    and (a['requests'] < b['requests'] or a['http_bytes'] < b['http_bytes'])
                    and a['p95_ms'] <= b['p95_ms'] + 3)
        decision = next((arm for arm, other in (('gateway', 'direct'), ('direct', 'gateway')) if eligible(arm, other)), 'unresolved')
        result[stratum] = {'decision': decision, 'arms': totals}
    return {'strata': result}


if __name__ == '__main__':
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: analysis.py TRACE.jsonl')
        print(json.dumps(analyze(sys.argv[1]), allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        sys.exit(1)
