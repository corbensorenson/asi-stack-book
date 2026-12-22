"""Paired requests for an observation, its comparison, and the method of testing it."""
from pathlib import Path
import json
import runpy
import sys

CASES = [
    ('With six approvals what share of customers understood the manual?',
     ['participant', 'understanding', 'graded']),
    ('After the reboot which version did the service actually serve after deployment?',
     ['runtime', 'version', 'loaded']),
    ('Which participants changed their choice after a recommendation?',
     ['participant', 'original choice', 'unaided']),
    ('What was the measured peak memory on our server?', ['runtime', 'high-water', 'memory']),
    ('How can we measure client preferences?', []),
    ('How should we measure peak memory on a server?', []),
    ('How many actual operators identified the correct action on the first attempt?',
     ['participant', 'identified', 'first response']),
    ('What level of agreement did human judges achieve in the rating exercise?',
     ['participant', 'independent judgments', 'same items']),
    ('How many real reviewers caught the defect while preserving the valid response?',
     ['participant', 'joint successes', 'valid response']),
    ('What was the measured round trip time on the live system?',
     ['runtime', 'dispatch', 'matching response']),
    ('How long were the measured cold start times on the deployment server?',
     ['runtime', 'cold start', 'readiness']),
    ('Is the expected score guaranteed on every draw?', ['universal', 'expected score', 'floor']),
    ('Can every overwritten record be recovered?', ['universal', 'histories', 'surviving state']),
    ('Does every protocol need exactly three batches to finish?', ['universal', 'stopping rule']),
    ('How should I test the peak memory of an application?', []),
    ('How can we measure agreement among human judges?', []),
]


def verify(site, output):
    reader = runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))
    results = []
    for question, required in CASES:
        rows, note = reader.search(question)
        if required:
            assert note.startswith('No ') and all(t in note for t in required), (question, note)
        else:
            assert rows and not note.startswith('No '), (question, note)
        results.append(dict(q=question, note=note, links=[row[2] for row in rows[:2]],
                            scope='question' if required or '?' in note else 'comparison'))
    output.write_text(json.dumps(results, ensure_ascii=False))
    print(len(results), 'evidence design controls passed')


if __name__ == '__main__':
    verify(*map(Path, sys.argv[1:]))
