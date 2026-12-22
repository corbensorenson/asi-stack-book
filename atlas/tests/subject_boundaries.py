"""Measurement identity in a follow-up, including nearby uses of the same noun."""
import json
from pathlib import Path
import runpy
import subprocess

HERE = Path(__file__).resolve().parents[1]


def test_subject_boundaries():
    resolver = runpy.run_path(str(HERE / 'lookup.py'))
    roles = json.loads((HERE / 'measurement.json').read_text())
    people = 'Pupils improved their exam scores.'
    machines = 'The compute cluster lost a node before recovery.'
    cases = [
        (people, 'Did an outside team see the gain after 12 months on fresh problems?',
         ('student performance', '12 months', 'unseen questions')),
        (people, 'Did other schools reproduce the improvement after three days?',
         ('student performance', 'three days')),
        (machines, 'What downtime did independent labs measure for six nodes at once?',
         ('distributed job', 'six nodes', 'concurrent failures')),
        (machines, 'Did other sites measure restart time while saving a checkpoint?',
         ('distributed job', 'checkpoint write')),
        (people, 'Did an independent group see the same gain in student models?', ()),
        (machines, 'How long did other sites allow staff to restart the workers?', ()),
        (people, 'How should we design an independent assessment of score gains?', ()),
        (machines, 'Did recovery take longer?', ()),
        (people, 'What did other schools pay for the work?', ()),
        ('Our workers recovered.', 'Did outside teams time the recovery?', ()),
        ('The student model took an exam.', 'Did outside teams see a training gain?', ()),
        (machines, 'What score did the students get at other schools?', ()),
    ]
    rows = []
    expected = []
    for lead, last, needed in cases:
        row = [resolver['words'](lead + ' ' + last), resolver['words'](last)]
        rows.append(row)
        note = resolver['subject_boundary'](*row, roles)
        if needed:
            assert note and all(term in note for term in needed), (row, note)
        else:
            assert note is None, (row, note)
        expected.append(note)
    js = """
    const fs=require('fs'),vm=require('vm'),env={};
    vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),env);
    const {rows,roles}=JSON.parse(fs.readFileSync(0,'utf8'));
    process.stdout.write(JSON.stringify(rows.map(row=>env.subjectBoundary(...row,roles))));
    """
    actual = subprocess.check_output(['node', '-e', js, str(HERE / 'web/resolve.js')],
                                     input=json.dumps(dict(rows=rows, roles=roles)).encode())
    assert json.loads(actual) == expected
    print(len(rows), 'subject and follow-up checks passed in both implementations')


if __name__ == '__main__':
    test_subject_boundaries()
