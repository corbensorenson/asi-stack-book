from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys

root = Path.cwd().resolve()
harness = root / 'experiments/knowledge_graph_navigation/agent-regression'
run = Path(__file__).resolve().parent
temp = Path('/tmp/asi-eligible-depth-confirmation-session-20261129')
temp.mkdir(exist_ok=True)
cli = os.environ['CODEX_APP_RUNTIME_CLI_PATH']
suite = json.loads((run / 'suite.json').read_text())
archives = dict(zip(('baseline', 'candidate'), map(Path, sys.argv[1:])))
jobs = [(panel, arm) for panel in sorted(suite['panels']) for arm in archives]

def participant(job):
    panel, arm = job
    key = f'{panel}-{arm}'
    journal = run / f'{key}-opens.json'
    answer = run / f'{key}-answers.md'
    assert not journal.exists() and not answer.exists(), key
    panel_file = root / suite['panels'][panel]['path']
    command = shlex.join(['python3.12', str(harness / 'regression.py'), 'read', '--suite', str(run / 'suite.json'),
                          arm, panel, str(archives[arm].resolve()), str(journal)])
    prompt = (
        f'You are a fresh participant in a matched project-mining comparison. Work in {root}. '
        f'Read only the four project briefs in {panel_file}. Use only this command for evidence and run each call '
        f'sequentially because they share a journal: {command} ROUTE [FIND]. Open index.html first. '
        'For a discovered JSON catalog of evidence records you may use ROUTE --batch '
        "'clue one' 'clue two' to match multiple clues in one open. Follow publicly discoverable routes, "
        'compute addresses from published instructions, and cite the exact location. Limit 18 opens, '
        '52000 displayed bytes total, 5500 per open. Use no other evidence sources. Do not inspect other '
        'sessions, rubric, or artifact internals. '
        f'Save answers headed by the four brief IDs in {answer}. For each brief, mine the book to see what is useful. '
        'Return up to two recommendations in order of usefulness, with fit, conventional baseline, exact citation, '
        'evidence scope, and a small first test with a decision rule. Give a plausible idea to pass on if warranted. '
        'An empty shortlist is valid. Report only completion.'
    )
    settings = ['-a', 'never', 'exec', '--ephemeral', '--ignore-user-config', '-C', str(root),
                '-s', 'workspace-write', '--model', 'gpt-6.1-sol', '-c', 'model_reasoning_effort="high"', '--json']
    (temp / f'{key}-prompt.txt').write_text(prompt + '\n')
    with (temp / f'{key}.jsonl').open('xb') as out, (temp / f'{key}.stderr').open('xb') as err:
        status = subprocess.run([cli, *settings, prompt], cwd=root,
                                stdin=subprocess.DEVNULL, stdout=out, stderr=err, check=False).returncode
    return key, status, journal.exists(), answer.exists()

with ThreadPoolExecutor(max_workers=4) as pool:
    outcomes = list(pool.map(participant, jobs))
for result in outcomes:
    print(*result, flush=True)
sys.exit(0 if all(status == 0 and journal and answer for _, status, journal, answer in outcomes) else 1)
