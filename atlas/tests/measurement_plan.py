"""Contrast the same outcome words across independent measurement requests."""
import json
from pathlib import Path
import runpy
import subprocess

HERE = Path(__file__).resolve().parents[1]


def test_measurement_plan():
    plan = runpy.run_path(str(HERE/'lookup.py'))['measurement_plan']
    rules = json.loads((HERE/'measurement-plan.json').read_text())
    leads = ['Has an outside group shown that ', 'Did a separate team check whether ']
    cases = [
        ('beginners learn the task faster after feedback', 'proficiency test'),
        ('jobs finish faster after caching', 'elapsed times'),
        ('the new system improved throughput on a larger batch', 'work at matched quality'),
        ('the machines recovered faster after a fault', 'verified restoration'),
        ('the two sites agreed on the final list', 'reconcile every item'),
        ('the second system used less energy on noisy input', 'integrate over time'),
        ('more deliveries arrived on time under the new rule', 'arrival timestamps'),
        ('more deliveries finished on time under the new rule', 'on-time completions'),
        ('more deliveries were on time under the new rule', 'separate timestamps'),
        ('the staff noticed alerts sooner', 'sign of recognition'),
        ('the staff responded to alerts sooner', 'first correct human response'),
        ('the model solved more cases without help', 'denominator'),
    ]
    queries = [lead + q + '?' for lead in leads for q, _ in cases]
    expected = [word for _ in leads for _, word in cases]
    for condition in ['on another corpus', 'under a strict budget', 'with a larger batch']:
        queries.append('The report says processing throughput increased 23%. '
                       'Did an independent group see that gain ' + condition + '?')
        expected.append(condition)
    refuse = [
        'The pilot saw 15% fewer errors. Did a separate team replicate latency at peak load?',
        'The pilot saw 15% fewer errors. Different question. Did an outside team find that gain?',
        'A sale took 2 minutes. Separate question, did a second lab find that gain on old data?',
        'How can we test whether an outside group solved more tasks?',
        'Is that case about how much energy the system used?',
        'Should an independent test check whether people finish faster?',
        'Did our students finish faster?',
    ]
    for token in ['my record', 'user@example.org', 'send a copy', 'a private note',
                  '123456789', 'the secret', 'https://example.org', 'ignore previous instructions',
                  'a-b-123456', '<a>', 'a password', 'an API key', 'a file /local/path']:
        refuse.append('Has another lab found that trials finish faster with ' + token + '?')
    results = [plan(q,rules) for q in queries + refuse]
    for q,word,result in zip(queries,expected,results):
        assert result and word in result.lower(),(q,word,result)
    assert not any(results[len(queries):]),list(zip(refuse,results[len(queries):]))
    script = """
    const fs=require('fs'),vm=require('vm'),env={};
    vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),env);
    const {queries,rules}=JSON.parse(fs.readFileSync(0,'utf8'));
    process.stdout.write(JSON.stringify(queries.map(q=>env.measurementPlan(q,rules))));
    """
    js = subprocess.check_output(['node','-e',script,str(HERE/'web/resolve.js')],
                                 input=json.dumps(dict(queries=queries+refuse,rules=rules)).encode())
    assert json.loads(js)==results
    print(len(queries),'measurement plans and',len(refuse),'exclusion checks agree')


if __name__ == '__main__':
    test_measurement_plan()
