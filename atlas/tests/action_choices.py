"""Local development checks. Independently vary the verb, object and competing reading."""
import json
from pathlib import Path
import runpy
import sys


# The intent label alone cannot establish the intended contrast. Require both
# phrases and two different passages that the reader can actually open.
EXAMPLES=[
    ('memory', 'cache', 'durable', 'five-states-not-one-memory', 'durable-memory-begins-with-events',
     ['Can we retain memory between calls?', 'Must memories persist across sessions?']),
    ('capacity', 'tokens', 'device', 'five-states-not-one-memory', 'which-memory-saving-can-fund-another-job',
     ['Is there enough space?', 'What if we ran short of room?']),
    ('proof', 'formal', 'empirical', 'proof-and-use-answer-different-questions', 'worked-proof-envelope-the-theorem-holds-the-adapter-differs',
     ['What evidence do you require for approval?', 'Which proof do I demand before signing?']),
    ('review', 'human', 'automated', 'verification-bandwidth-is-qualified-capacity', 'reader-judge-audit',
     ['May another person inspect this?', 'Can we assign a second reviewer?']),
    ('transfer', 'generalization', 'retention', 'who-can-diagnose-the-next-failure', 'forward-transfer-is-the-admission-test-for-reusable-knowledge',
     ['Does the ability carry over?', 'How can we tell if these skills generalize?']),
    ('withdrawal', 'team', 'component', 'withdrawal-drill', 'forward-transfer-is-the-admission-test-for-reusable-knowledge',
     ['What is lost without the tool?', 'What if our assistant is disabled?']),
    ('answer', 'format', 'correctness', 'choice-in-a-refusal', 'evidence-has-a-denominator',
     ['Why was my output rejected?', 'How is the answer scored?']),
    ('independence', 'source', 'incentives', 'independence-is-a-dependency-graph', 'verifier-replacement-independent-review',
     ['Are these opinions independent?', 'Are the two reviews correlated?']),
    ('record', 'source', 'grant', 'proposal-approval-effect-and-release', 'the-strongest-simpler-baseline',
     ['Which log can I trust?', 'Which records are authoritative?']),
    ('retry', 'timeout', 'model', 'decide-whether-to-retry-hold-or-close', 'checker-as-author',
     ['Should we repeat after a failure?', 'May I try again if it fails?']),
]


def verify(site,output):
    lib=runpy.run_path(str(site/'explore/lookup.py'))
    reader=lib['Reader'](str(site))
    policy=reader.get('explore/seek.json')['intents']
    tests=[]
    failures=[]
    for sense,a,b,x,y,questions in EXAMPLES:
        for q in questions:
            choice=lib['decision_sense'](lib['words'](q),policy)
            rows,note=reader.search(q)
            anchors={row[2].split('#')[-1]:row for row in rows[:20]}
            if (choice!=sense or '?' not in note or a not in note.lower() or b not in note.lower()
                    or x not in anchors or y not in anchors):
                failures.append((q,choice,note[:70],x in anchors,y in anchors))
                continue
            for target in (x,y):
                passage=reader.open(anchors[target])
                assert passage['heading'] and passage['excerpt']
            tests.append(dict(q=q,scope='comparison',note=note,links=[r[2] for r in rows[:2]]))
    for q in ['Does an independent reviewer have a contractual conflict with the vendor?',
              'Did 52 reviewers make independent measurements?',
              'We need memory for a cache across 4000 requests.',
              'Does memory use depend on batch size and cache precision?',
              'Do reviewers trust records when reviewers are independent and records are current?']:
        assert lib['decision_sense'](lib['words'](q),policy) is None,q
    if failures:raise AssertionError(failures)
    output.write_text(json.dumps(tests,ensure_ascii=False))
    print(len(tests),'wording variants with two opened readings each and five specificity controls passed')


if __name__=='__main__':
    verify(Path(sys.argv[1]),Path(sys.argv[2]))
