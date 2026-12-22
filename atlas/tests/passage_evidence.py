"""Public controls for source-bound limits. No private evaluation requests."""
from pathlib import Path
import json
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from lexicon import passage_mask, passage_tests
from lookup import passage_limit, words


def exercise():
    tests, groups = passage_tests()
    asks = [q for q,_ in groups]
    # Keep the question constant. An unrelated second hit cannot veto a
    # suitable first hit and a third hit cannot authorize a warning.
    rows = [[str(i), '', '/'+str(i), 'Passage'] for i in range(3)]
    controls = []
    for text, question, required in [
        ('Survey respondents supplied reports.', 'How many nonrespondents suffered a loss but never called?', 'nonrespondents'),
        ('A simulated controller.', 'How far did the physical arm move in measured displacement?', 'position trace'),
        ('The receiver acknowledged a message.', 'Which canceled orders did the receiver actually fulfill?', 'execution'),
        ('The queue has an estimated duration.', 'How many minutes actually passed before approval?', 'timestamps'),
        ('Marginal coverage.', 'Must an accuracy floor hold for every subgroup?', 'pooled'),
        ('The observations fit two candidates.', 'Is this the only possible law outside the sample?', 'rival'),
        ('Electricity use in kWh.', 'Must the energy always stay unchanged?', 'additive'),
        ('Each supplier lists a backup.', 'Can a single outage never break both providers?', 'upstream'),
        ('The sample uses probability weights.', 'Can weights always recover outcomes for unobserved cases?', 'observation probability'),
    ]:
        mask = passage_mask(text, tests)
        for pos in range(3):
            basis = {str(pos): mask}
            q = words(question)
            value = passage_limit(q, rows, basis, asks, lambda n: groups[n][1])
            if pos < 2:
                assert value and required in value, (question, value)
            else:
                assert value is None, question
            controls.append([q, basis, value])
        # A request to design an experiment calls for a method.
        q = 'design a study to answer ' + words(question)
        basis = {'0': mask}
        assert not passage_limit(q, rows, basis, asks, lambda n: groups[n][1])
        controls.append([q, basis, None])
    js = """
    const fs=require('fs'),vm=require('vm'),ctx={};
    vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),ctx);
    const [groups,rows,cases]=JSON.parse(fs.readFileSync(0,'utf8'));
    Promise.all(cases.map(([q,b])=>ctx.passageLimit(q,rows,new Map(Object.entries(b)),groups.map(g=>g[0]),async n=>groups[n][1])))
      .then(values=>process.stdout.write(JSON.stringify(values)));
    """
    got = subprocess.check_output(['node','-e',js,str(HERE/'web/resolve.js')],
        input=json.dumps([groups,rows,controls]).encode())
    assert json.loads(got) == [v for _,_,v in controls]
    print(len(controls), 'Python and JavaScript source and request controls passed')


def verify(site):
    read = lambda p: json.loads(p.read_bytes())
    tests, groups = passage_tests()
    reader = runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))
    assert reader.get('explore/seek.json')['intents']['passageAsks'] == [q for q,_ in groups]
    for n, (_,rules) in enumerate(groups):
        assert reader.get(f'explore/senses/evidence-passages-{n}.json')['rules'] == rules
    actual = {}
    for path in (site/'explore/landing').glob('*.json'):
        record = reader.get(str(path.relative_to(site)))
        assert len(record['rows']) == len(record['basis'])
        for row, value in zip(record['rows'],record['basis']):
            if row[3] != 'Passage':
                assert not value
            else:
                assert row[0] not in actual
                actual[row[0]] = value
    found = 0
    for v in read(site/'agent/sections.json')['volumes']:
        for s in v['sections']:
            mask = passage_mask(read(site/s['file'])['text'],tests)
            assert actual.pop(v['id']+'#'+s['anchor']) == mask
            found += 1
    assert not actual
    print(found,'passage bindings checked against the pinned book')


if __name__ == '__main__':
    exercise()
    if len(sys.argv)>1:
        verify(Path(sys.argv[1]))
