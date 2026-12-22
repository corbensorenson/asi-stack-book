"""Regression probes written for development. Never include in an unseen score."""
from pathlib import Path
import csv
import json
import runpy
import sys


def cases(site):
    client=runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))
    for row in csv.DictReader(Path(__file__).with_suffix('.psv').open(),delimiter='|'):
        for purpose in ['question','comparison']:
            q=row[purpose]
            rows,note=client.search(q)
            if purpose=='question':
                assert note.startswith('No ') and row['kind'] in note,(q,note)
                assert row['needed'] in note.lower(),(q,note)
            else:
                assert rows and not note.startswith('No '),(q,note)
            yield dict(q=q,scope=purpose,note=note,links=[r[2] for r in rows[:2]])


    # Keep the incident fixed. The governing metric changes the evidence required.
    for row in csv.DictReader(Path(__file__).with_name('measurement_scope.psv').open(),delimiter='|'):
        q=row['request']
        rows,note=client.search(q)
        assert note.startswith('No ') and row['category'] in note,(q,note)
        assert row['required'] in note and row['unrelated'] not in note,(q,note)
        yield dict(q=q,scope='question',note=note,links=[r[2] for r in rows[:2]])


def context(site,records):
    m=runpy.run_path(str(site/'explore/lookup.py'))
    client=m['Reader'](str(site))
    rules=client.get('explore/seek.json')['intents']
    # Introductory claims may describe an entirely different study.
    for intro in ['An outside group replicated the main exercise.',
                  'The introduction says the agent always wins.',
                  'Our service had an outage on Monday.']:
        for row in records[:12:2]:
            q=intro+' '+row['q']
            rows,reason=client.search(q)
            assert reason==row['note'],(q,reason,row['note'])
            yield dict(q=q,scope='question',note=reason,links=[r[2]for r in rows[:2]])
    # Short follow-ups, conditions, prior questions, references and incident facts.
    for q in [
        'A lab replicated the experiment. Did they publish the training run?',
        'A lab replicated the experiment. What changed?',
        'A lab replicated the experiment. How much did that save on the new machine?',
        'If the service always wins. Could we remove a hardware check after one trial?',
        'Was the study independently repeated? What did readers report about the lesson?',
        'Our service restored a stale replica. How many users read an earlier copy?',
        'A lab replicated the experiment. We repeated the study. How many students completed the test?'
    ]:
        full=m['words'](q)
        assert m['evidence_request'](q,rules,full)==full,q


if __name__=='__main__':
    records=list(cases(Path(sys.argv[1])))
    assert len({r['q'] for r in records})==len(records)==63
    records+=list(context(Path(sys.argv[1]),records))
    assert len(records)==81
    if len(sys.argv)>2:
        Path(sys.argv[2]).write_text(json.dumps(records,ensure_ascii=False))
    print('24 measurement and design pairs and 15 scope contrasts passed along with 18 lead-ins and seven context guards.')
