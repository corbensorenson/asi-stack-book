"""Check that a study condition survives changes in the reported outcome."""
import json
from pathlib import Path
import runpy
import sys


def cases():
    for outcome, observed in [
        ('lower energy use', 'energy'),
        ('fewer false alarms', 'negatives'),
        ('accuracy improvement', 'denominator'),
        ('throughput increase', 'elapsed interval'),
        ('better calibration', 'probabilities'),
    ]:
        for design, held in [
            ('using their own code', 'implementation'),
            ('with the original cutoff', 'threshold'),
            ('on a fresh sample', 'sample'),
            ('under the same compute budget', 'budget'),
        ]:
            yield f'Did another lab reproduce the {outcome} {design}?', (observed, held, 'baseline')
    yield ('Has an outside lab replicated the accuracy increase after excluding training duplicates?',
           ('denominator', 'filtering', 'baseline'))
    yield ('Did another group replicate the same ranking with a fixed budget?',
           ('ranking', 'budget'))
    yield ('Did an independent team confirm the sensitivity at the original cutoff?',
           ('positives', 'threshold'))
    yield ('Who else saw a lower error rate on a new sample?', ('grades', 'sample', 'baseline'))
    yield ('Did other groups see lower training loss on the same hardware?',
           ('training loss', 'held-out', 'hardware'))
    yield ('Have unrelated researchers found fewer failures after the rewrite on their own machines?',
           ('which cases', 'setup'))
    yield ('Did anyone else see higher recall at a fixed false positive rate?',
           ('operating point', 'recall'))
    yield ('A crash can lose two steps. Has another team tested that bound?',
           ('lost', 'bound'))
    yield ('Did other groups see a drop in latency rather than energy use on the same hardware?',
           ('latency', 'hardware'))
    yield ('When does adding a second reviewer change the decision?', ())
    yield ('How should we measure whether another team got the same gain?', ())
    yield ('What would count as independent evidence of lower power use?', ())
    yield ('How could I repeat the accuracy test on a fresh sample?', ())
    yield ('How do I design a replication with different hardware?', ())


def check(site, output):
    reader = runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))
    results = []
    for q, terms in cases():
        rows, note = reader.search(q)
        if terms:
            assert note.startswith('No independent replication') and all(t in note for t in terms), (q, note)
        else:
            assert rows and not note.startswith('No '), (q, note)
        if 'rather than energy' in q:
            assert 'energy' not in note, note
        results.append(dict(q=q, links=[x[2] for x in rows[:2]], note=note,
                            scope='question' if terms or '?' in note else 'comparison'))
    output.write_text(json.dumps(results, ensure_ascii=False))
    print(len(results), 'repeat-study comparisons and controls passed')


if __name__ == '__main__':
    check(*map(Path, sys.argv[1:]))
