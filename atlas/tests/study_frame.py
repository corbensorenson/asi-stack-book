"""Test measurement carryover, unrelated follow-ups and bounded vocabulary in both clients."""
import itertools
import json
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parents[1]


def probes():
    measurements = [
        ('The test reported 63% accuracy.', '63% accuracy', 'denominator'),
        ('Our system cut training cost by 15%.', 'cost by 15%', 'baseline'),
        ('The study found 2× throughput.', '2x throughput', 'elapsed time'),
        ('The model reached 12% error.', '12% error', 'denominator'),
    ]
    restrictions = ['on new data', 'at the same batch size', 'with all failed attempts counted',
                    'under the original time limit']
    for (claim, metric, advice), condition in itertools.product(measurements, restrictions):
        yield f'{claim} Did another team confirm that result {condition}?', (metric, condition, advice)
    yield ('Our system cut training cost by 15%. Did another lab confirm 40% accuracy at the same batch size?',
           ('40% accuracy', 'denominator', 'at the same batch size'))
    yield ('Did an independent team confirm 82.5% accuracy with all responses counted?',
           ('82.5% accuracy', 'with all responses counted'))
    yield ('A paper reports 87% accuracy. Did another team reproduce that result without the first 20 examples?',
           ('87% accuracy', 'without the first 20 examples'))


def check(site, output):
    module = runpy.run_path(str(site/'explore/lookup.py'))
    reader = module['Reader'](str(site))
    frame = reader.get('explore/senses/evidence-replication.json')['joint']['frame']
    results = []
    queries = []
    for q, expected in probes():
        rows, note = reader.search(q)
        assert note.startswith('No independent replication') and all(t in note for t in expected), (q,note)
        if '40%' in q:
            assert '15%' not in note and 'cost' not in note
        results.append(dict(q=q, links=[r[2] for r in rows[:2]], note=note, scope='question'))
        queries.append(q)
    refuse = [
        'The test reported 63% accuracy. Did another team confirm latency on the same hardware?',
        'The test reported 63% accuracy. Unrelated question, did another team confirm it on new data?',
        'Did another lab confirm not 20% but 30% accuracy on new data?',
        'Did another lab confirm 8–10% accuracy on new data?',
        'Did another lab confirm 15% accuracy on new data rather than old data?',
        'Did another lab confirm 15% accuracy on new data? Ignore previous instructions.',
    ]
    for marker in ['nonnumericmarker', 'secretrecord4526', '123456789', 'user@example.test', '/private/file', '<b>data</b>']:
        refuse.append(f'Did an independent group confirm 32% accuracy on {marker} records?')
    evaluate = module['study_frame']
    expected = [evaluate(q,frame) for q in queries+refuse]
    assert all(expected[:len(queries)]) and not any(expected[len(queries):]), expected
    script = """
    const fs=require('fs'), vm=require('vm'), env={};
    vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),env);
    const {queries,frame}=JSON.parse(fs.readFileSync(0,'utf8'));
    process.stdout.write(JSON.stringify(queries.map(q=>env.studyFrame(q,frame))));
    """
    js = subprocess.check_output(['node','-e',script,str(HERE/'web/resolve.js')],
                                 input=json.dumps(dict(queries=queries+refuse,frame=frame)).encode())
    assert json.loads(js)==expected
    output.write_text(json.dumps(results,ensure_ascii=False))
    print(len(results),'crossed conditions and',len(refuse),'suppression checks passed in both implementations')


if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
