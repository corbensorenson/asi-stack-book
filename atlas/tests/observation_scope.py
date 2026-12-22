"""An exclusion, example or unit change must not silently change who was observed."""
import json
from pathlib import Path
import runpy
import subprocess

HERE = Path(__file__).resolve().parents[1]


def test_observation_scope():
    m = runpy.run_path(str(HERE/'lookup.py'))
    rules = json.loads((HERE/'observation-scope.json').read_text())
    cases = [
        ('how many jobs did the server drop excluding those cancelled by workers', 'system failures'),
        ('how many staff noticed a swapped amount before final approval', 'flagged'),
        ('how many technicians finished the repair within the hour', 'deadline'),
        ('how many staff hours were spent per successful delivery', 'unsuccessful'),
        ('did reviewers retract a decision after hearing the appeal', 'original'),
        ('how many people still remembered the skill after two years', 'baseline'),
        ('how many students dropped out after the workshop', 'at risk'),
        ('how long did mechanics take to finish when checking by hand', 'requested unit'),
        ('what was the median time technicians spent actively reviewing the order', 'median of those unit'),
        ('how much time did workers spend per verified order', 'rejected and unfinished'),
        ('how many messages did the scheduler drop when no operator was assigned', 'system failures'),
        ('how often did crews redirect vehicles after the closure and arrive sooner', 'unchanged route'),
        ('how many faults did the system catch before alerting teachers', None),
        ('how should we measure who dropped out after the trial', None),
        ('in a toy example how many users quit after a day', None),
        ('did the machine finish before the technicians', None),
        ('did the crew spot the fault', None),
        ('what if a teacher noticed a typo before returning the paper', None),
    ]
    answers = []
    for text,expected in cases:
        result = m['field_notice'](text,rules,False) if m['field_request'](text) else None
        assert (result is None if expected is None else result and expected in result), (text,result)
        answers.append(result)
    script = """
const fs=require('fs'),vm=require('vm'),env={};
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),env);
const [questions,rules]=JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(questions.map(([q])=>env.fieldRequest(q)?env.fieldNotice(q,rules,false):null)));
"""
    actual = subprocess.check_output(['node','-e',script,str(HERE/'web/resolve.js')],
                                    input=json.dumps([cases,rules]).encode())
    assert json.loads(actual) == answers
    print(len(cases),'actor, event and exclusion checks passed in both implementations')


if __name__ == '__main__':
    test_observation_scope()
