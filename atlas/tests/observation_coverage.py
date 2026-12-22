"""Locate lost field requests without treating a rule hit as a correct answer.

Usage: python atlas/tests/observation_coverage.py SITE RETIRED.json
Read a local compiled site and retired [{group, q}, ...] inputs only.
Report aggregate counts. No questions or generated notices are printed.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import runpy
import sys


def audit(site, requests):
    lib = runpy.run_path(str(site / 'explore/lookup.py'))
    class Probe(lib['Reader']):
        def get(self, name):
            reads.append(name)
            return super().get(name)

    reads = []
    reader = Probe(str(site.resolve()))
    trigger = reader.get('explore/seek.json')['intents']['recordTrigger']
    path = 'explore/senses/evidence-records.json'
    policy = reader.get(path)
    totals = defaultdict(Counter)
    for row in requests:
        text = lib['words'](row['q'])
        counts = totals[row['group']]
        counts['requests'] += 1
        def hit(pattern):
            return re.search(r'(?:^| )(' + pattern + r')(?= |$)', text)
        # Full search can bypass this branch for methods, source identifiers
        # and replication. Observe reads independently of the rule ablations.
        reads.clear()
        _, notice = reader.search(row['q'])
        counts['explicit_no'] += notice.startswith('No ') and not notice.startswith('No matching record')
        counts['packet_requested'] += path in reads
        counts['lexical_trigger'] += bool(hit(trigger))
        counts['record_if_always_loaded'] += bool(lib['observation_record'](text, policy))
        # A record without context or intent checks may be inappropriate.
        # This upper bound only counts the menu of available descriptions.
        available = [s for _, tests, s in policy['records'] if all(map(hit, tests))]
        counts['any_matching_measure'] += bool(available)
        counts['displayed_record'] += any(notice.startswith(s) for s in available)
    return dict(totals)


if __name__ == '__main__':
    root, file = map(Path, sys.argv[1:])
    print(json.dumps(audit(root, json.loads(file.read_bytes())), indent=2, sort_keys=True))
