"""Check that a reader can take both routes and that a design is not an observation."""
from pathlib import Path
import json
import runpy
import sys


def check(site, output):
    module = runpy.run_path(str(site / 'explore/lookup.py'))
    reader = module['Reader'](str(site))
    records = []

    def lookup(q):
        rows, note = reader.search(q)
        records.append(dict(q=q, links=[r[2] for r in rows[:2]], note=note,
                            scope='question' if '?' in note or note.startswith('No ') else 'comparison'))
        return rows, note

    source = Path(__file__).resolve().parents[1] / 'reader-choices.psv'
    for line in source.read_text().splitlines()[1:]:
        term, _, _, left, first, right, second = line.split('|')
        rows, note = lookup('Explain ' + term + '.')
        assert [r[0] for r in rows[:2]] == [first, second], (term, rows)
        assert left in note and right in note and '?' in note
        for row in rows[:2]:
            assert reader.open(row)['excerpt'] and row[2].endswith('#'+row[0].split('#')[1])

    for q, a, b in [
        ('Which workers should be replaced?', 'specialist', 'person'),
        ('How should responsibilities be allocated?', 'dependent tasks', 'skill'),
        ('How are sources verified?', 'sensor', 'document'),
        ('Who sets our priorities?', 'user', 'standing objective'),
        ('What if my contract was breached?', 'block', 'incident'),
        ('Should we deploy this locally?', 'workload', 'sensitive'),
        ('Why did the grade improve?', 'answer', 'grader'),
        ('Should we reuse the benchmark?', 'exposure', 'environment'),
        ('Can I undo that action?', 'restore', 'external'),
        ('How should we count attempts?', 'retry', 'entire job'),
        ('Can I trust an old evaluation?', 'belief', 'release'),
    ]:
        rows, note = lookup(q)
        assert len(rows) >= 2 and '?' in note and a in note and b in note, (q, note)

    for q, terms in [
        ('Did students later check citations as they said they would?', ('stated intention', 'observed')),
        ('Did the people report feeling more confident?', ('self-reports', 'confidence')),
        ('Did trainees improve their pretest and posttest scores?', ('baseline', 'follow-up')),
        ('Have patients rated the service as fair?', ('ratings', 'fairness')),
        ('Who independently repeated the experiment with newly written clinical cases and different graders?',
         ('fresh sample', 'independent annotations')),
        ('What are the observed processor timings for each phase?', ('timing trace', 'stage start')),
        ('Do extra passes always improve accuracy?', ('accuracy gain', 'lost')),
        ('Can we prove that patching always beats fresh generation?', ('repair', 'generation')),
        ('Does agreement always mean better decisions?', ('agreement', 'outcomes')),
        ('Can a simulation guarantee physical safety?', ('simulation', 'physical')),
        ('Can a verified contract guarantee user intent?', ('intent', 'specification')),
        ('How many reviewers make a mistake impossible?', ('reviewer', 'common error')),
        ('What share of hidden manipulation did the monitor catch?', ('detection', 'false alarms')),
        ('How much of the improvement came from the encoder alone?', ('isolates', 'matched cost')),
        ('Does a formal proof make the objective morally right?', ('morally', 'encoded')),
        ('Which benchmark was fastest on my laptop?', ('runtime', 'hardware')),
        ('Which physical fault caused this interruption?', ('diagnosis', 'inspection')),
        ('How much did the failure rate decrease in production?', ('error rate', 'eligible')),
        ('What did employees say in the survey about changes?', ('participant',)),
        ('Did the firm see a payroll change?', ('payroll', 'deployment')),
    ]:
        _, note = lookup(q)
        assert note.startswith('No ') and all(t in note for t in terms), (q, note)
    for q in ['How should we test simulated controls before deployment?',
              'How can we test for a hardware failure?',
              'What are the tradeoffs of better reviewers in the simulation?',
              'How should we collect device timings?',
              'What if the test performance improves on a new task?',
              'How could I measure detection errors for deceptive behavior?',
              'How should we measure errors made by reviewers?']:
        rows, note = lookup(q)
        assert rows and not note.startswith('No '), (q, note)
    output.write_text(json.dumps(records, ensure_ascii=False))
    print(len(records), 'reading, interpretation and measurement controls verified')


if __name__ == '__main__':
    check(Path(sys.argv[1]), Path(sys.argv[2]))
