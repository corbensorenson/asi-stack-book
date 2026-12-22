"""Cross a workload and an observable without mistaking people for clocks."""
import json
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parents[1]


def check():
    lib = runpy.run_path(str(HERE/'lookup.py'))
    policy = {'operating': json.loads((HERE/'operating-measures.json').read_bytes())}
    examples = [
        ('At what traffic level did the production queue become overloaded?', 'offered load'),
        ('When did the measured arrival rate reach the capacity limit?', 'saturation'),
        ('How many student records per hour did the live pipeline process?', 'successful completions'),
        ('How many jobs per minute did the real server sustain?', 'production throughput'),
        ('What was the measured CPU time for compiling the report?', 'CPU counters'),
        ('How many minutes did the search budget take on the actual hardware?', 'wall time'),
        ('Did the physical valve close within 25 ms?', 'sensor trace'),
        ('How long did the real vehicle take to stop?', 'failures to stop'),
        ('What was the total overtime paid to deployed workers?', 'standby pay'),
        ('How much power draw did the live cluster report?', 'concurrent load'),
        ('What was the observed packet delay distribution?', 'transport endpoints'),
        ('What was the measured network p99 latency?', 'tail percentile'),
    ]
    controls = [
        'How should we plan a production saturation experiment?',
        'What was the hypothetical service capacity limit?',
        'Did a second group reproduce the measured network p99 latency?',
        'How many jobs per minute would the deployed system handle?',
        'Did the physical valve close within the limit in every trial?',
        'Did the physical valve close within 12 ms compared with manual control?',
        'What was the observed response time for a reader?',
        'What was the observed p99 latency on the regional rail network?',
        'How many measured tokens per user were available?',
        'What is the peak power rating on the device?',
        'What was the measured CPU time for a run and the elapsed time on both machines over ten iterations?',
        'Did the physical sensor record a signal within 10 seconds?',
    ]
    prompts = [lib['words'](q) for q in [q for q, _ in examples] + controls]
    results = [lib['operating_notice'](q, policy) for q in prompts]
    for j, (q, expected) in enumerate(examples):
        assert results[j] and results[j].startswith('No ') and expected in results[j], q
    for q, notice in zip(controls, results[len(examples):], strict=True):
        assert notice is None, (q, notice)
    script = """
    const fs=require('fs'),vm=require('vm'),env={};
    vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),env);
    const [questions,policy]=JSON.parse(fs.readFileSync(0,'utf8'));
    process.stdout.write(JSON.stringify(questions.map(q=>env.operatingNotice(q,policy))));
    """
    js = subprocess.check_output(['node','-e',script,str(HERE/'web/resolve.js')],
                                 input=json.dumps([prompts,policy]).encode())
    assert json.loads(js) == results
    print(len(examples), 'operating measures and', len(controls), 'exclusions agree in both implementations')


if __name__ == '__main__':
    check()
