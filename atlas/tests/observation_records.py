"""Check that a request for records differs from a request for a procedure."""
import json
from pathlib import Path
import re
import runpy
import subprocess

HERE = Path(__file__).resolve().parents[1]


def check():
    lib = runpy.run_path(str(HERE / 'lookup.py'))
    rules = json.loads((HERE / 'observation-records.json').read_text())
    requests = [
        'What storage is still free on our production host?',
        'What was the live service p95 latency yesterday?',
        'Which cache is my running process reading from?',
        'What is the next batch after resume on my running trainer?',
        'Have all our replicas synced today?',
        'Who on our team is available this morning?',
        'Give me the interview testimony from users.',
        'Did customers feel safe after using it?',
        'Who saw the hint first among my learners?',
        'How long did volunteers take to finish individually?',
        'What build is our production endpoint serving?',
        'How many jobs are pending on our production cluster?',
        'Is my server reachable now?',
    ]
    controls = [
        'How do I check which build my live service is running?',
        'Suppose my host is down now. What should I try?',
        'Is our simulated deployment running today?',
        'What did the exercise say about participant interviews?',
        'Design a survey about whether students feel safe.',
        'Were trust ratings from separate users who verified the answers?',
        'Which model is best for my project?',
        'What was our historical peak memory allocation?',
        'How many hours did the example take by person?',
        'Which database can my running process use?',
        'Which store is loaded and how many requests are queued on my current host?',
    ]
    samples = [lib['words'](q) for q in requests + controls]
    def select(text):
        if re.search(r'(?:^| )(' + rules['trigger'] + r')(?= |$)', text):
            return lib['observation_record'](text, rules)
    results = [select(s) for s in samples]
    expected = [r[2] for r in rules['records']] + [None] * len(controls)
    assert results == expected, [q for q, r, e in zip(samples, results, expected) if r != e]
    script = r"""
    const fs=require('fs'),vm=require('vm'),env={};
    vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),env);
    const [questions,rules]=JSON.parse(fs.readFileSync(0,'utf8'));
    const test=new RegExp('(?:^| )('+rules.trigger+')(?= |$)');
    process.stdout.write(JSON.stringify(questions.map(q=>test.test(q)?env.observationRecord(q,rules):null)));
    """
    js = subprocess.check_output(['node', '-e', script, str(HERE / 'web/resolve.js')],
                                 input=json.dumps([samples, rules]).encode())
    assert json.loads(js) == expected
    print(len(requests), 'records and', len(controls), 'exclusions agree in both implementations')


if __name__ == '__main__':
    check()
