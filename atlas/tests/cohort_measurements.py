"""Check that changing the observation changes the design, without quoting free text."""
from pathlib import Path
import json
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parents[1]


def test_cohorts():
    plan = runpy.run_path(str(HERE/'lookup.py'))['cohort_notice']
    rules = json.loads((HERE/'cohort.json').read_text())
    cases = [
        ('how many readers solved the puzzle unaided a month later', ('unaided','a month','assigned')),
        ('how many people solved the puzzle without hints two weeks later', ('unaided','two weeks')),
        ('how many volunteers solved the puzzle without hints 16 days later', ('16 days','unaided')),
        ('how many novice readers spotted a mistake before the explanation', ('flagged','before','novices')),
        ('what proportion of students spotted a typo within six minutes', ('detection','deadline')),
        ('what share of trainees completed a new task with a partner', ('solo','unseen')),
        ('did trainees lose skill after three weeks', ('baseline','three weeks')),
        ('how many users changed their minds after the recommendation', ('original','both directions')),
        ('what was the dropout rate for students versus the control group', ('withdrawals','allocated')),
        ('how many hours did staff spend repairing the device', ('person-time','unfinished')),
        ('how long did staff take to finish the review', ('completion time','distribution')),
    ]
    reject = [
        'what did the students predict before they saw the answer key',
        'what were learners told before reading the answer sheet',
        'how many hours did staff save repairing the device',
        'did anyone measure the dropout rate of the model',
        'did readers improve on the notice exercise a month later',
        'did students find the lesson easier than the first one',
        'how many errors did the model detect before showing students',
        'how many reviewers caught errors without losing correct decisions',
        'what if readers solved the quiz without help',
        'how should we measure whether students solved the quiz unaided',
        'how many staff lost their badges after a week',
        'how many people changed their addresses after the survey',
        'what fraction of trainees completed a task on the first attempt',
    ]
    prompts = [q for q,_ in cases] + reject
    actual = [plan(q,rules) for q in prompts]
    for (q,terms), result in zip(cases,actual):
        assert result and all(w in result for w in terms), (q,result)
    for q,result in zip(reject,actual[len(cases):],strict=True):
        assert result is None, (q,result)
    for suffix in ('after 123456 days','after two months and three weeks','after custom days'):
        result = plan('how many students retained the skill '+suffix,rules)
        assert result and 'interval of' not in result
    code = """
const fs=require('fs'),vm=require('vm'),env={};
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),env);
const [questions,rules]=JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(questions.map(q=>env.cohortNotice(q,rules))));
"""
    reply = subprocess.check_output(['node','-e',code,str(HERE/'web/resolve.js')],
                                    input=json.dumps([prompts,rules]).encode())
    assert json.loads(reply) == actual
    print(len(cases),'cohort outcomes,',len(reject),'exclusions and three interval checks passed')


if __name__ == '__main__':
    test_cohorts()
