"""Cross outcomes with observation conditions. Keep method questions answerable."""
import json
from pathlib import Path
import runpy
import sys

CASES = [
    ('How many real students spotted the mistake before the instructor explained it?',
     ['participant', 'flagged', 'before the specified event']),
    ('What fraction of students identified the flaw with a partner?',
     ['participant', 'flagged', 'group and solo']),
    ('How many real participants consulted the manual on their own?',
     ['participant', 'consulted', 'unaided']),
    ('What was the measured accuracy of students working alone?',
     ['participant', 'accuracy', 'group and solo']),
    ('Did an independent group reproduce the pass rate on new hardware?',
     ['independent replication', 'grades', 'setup']),
    ('Has an outside lab verified the timeout count using new samples?',
     ['independent replication', 'deadlines', 'sample']),
    ('How many duplicate payments did the live service block after subtracting chargebacks?',
     ['runtime', 'duplicate postings', 'net effects']),
    ('How many obsolete drafts did the live check block last quarter?',
     ['runtime', 'stale', 'period']),
    ('Can a predictive probe always identify the cause of a decision?',
     ['universal', 'common cause', 'Intervene']),
    ('Does adding a correct lemma guarantee more proofs under a fixed finite budget?',
     ['universal', 'reorder', 'lost']),
    ('How many production releases shipped to customers with confirmed installations?',
     ['runtime', 'confirmed installations']),
    ('What is the measured p95 latency for external users?', ['runtime', 'latency']),
    ('Did an outside lab independently repeat the latency experiment with external clients?',
     ['independent replication', 'team']),
    ('How can I test whether learners found the defect before the exam?', []),
    ('What is the measured accuracy of students?', ['participant', 'population']),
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
    print(len(results), 'qualified observation controls passed')


if __name__ == '__main__':
    verify(*map(Path, sys.argv[1:]))
