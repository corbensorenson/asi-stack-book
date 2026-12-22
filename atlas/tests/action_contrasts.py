"""Require two usable routes, and let distinguishing details override the pair."""
import json
from pathlib import Path
import runpy
import sys


QUESTIONS = {
    'context allowance': 'How much context can we afford?',
    'temperature choice': 'Should we adjust the temperature?',
    'teaching method': 'What kind of instruction helps a student?',
    'learning a rule': 'Has our model learned the pattern?',
    'deadline failure': 'What happens if we miss a deadline?',
    'handoff planning': 'How do I organize a handover?',
    'branch isolation': 'How do you isolate branches?',
    'correction durability': 'Will my corrections persist?',
    'fresh sampling': 'Do I need another draw?',
    'grading validity': 'Is this grade reliable?',
    'valid response': 'Which outputs count as acceptable?',
    'checkpoint recovery': 'Can I go back to an earlier checkpoint?',
    'cost of verification': 'Can we afford another check?',
    'verification capacity': 'How much checking can we afford?',
    'proof utility': 'How useful is a proof?',
    'handoff evidence': 'How do I confirm a handoff?',
    'verification failure': 'Why did this verifier fail?',
    'helper removal': 'What happens if I remove the helper?',
}


def check(site, output):
    module = runpy.run_path(str(site / 'explore/lookup.py'))
    reader = module['Reader'](str(site))
    intent = reader.get('explore/seek.json')['intents']
    records = []
    source = Path(__file__).resolve().parents[1] / 'reader-contrasts.psv'
    prompts = set()
    for line in source.read_text().splitlines()[1:]:
        term, _, _, left, first, right, second, _ = line.split('|')
        q = QUESTIONS[term]
        rows, note = reader.search(q)
        assert [r[0] for r in rows[:2]] == [first, second], (q, note)
        assert left in note and right in note and '?' in note
        prompts.add(note)
        for row in rows[:2]:
            assert reader.open(row)['excerpt'] and row[2].endswith('#'+row[0].split('#')[1])
        records.append(dict(q=q, note=note, links=[r[2] for r in rows[:2]], scope='question'))
    assert len(prompts) == len(QUESTIONS)

    for q in [
        'What should we budget for verification?',
        'How do I adjust decoder temperature?',
        'How do I set the temperature for distillation?',
        'How much context fits in GPU memory?',
        'Do corrections survive a database restart?',
        'How do we isolate branches in Git?',
        'Why did my maze verifier fail?',
        'What happens if we miss a request deadline?',
        'Should we restore the optimizer checkpoint?',
        'What happens if we remove a proof helper?',
        'How do I adjust temperature to 0.5?',
    ]:
        assert not module['decision_sense'](module['words'](q), intent, contrast=True), q
        rows, note = reader.search(q)
        assert note not in prompts, q
        # Ordinary reading leads have client-specific captions. A choice
        # or a missing measurement must have the same notice everywhere.
        scope = 'question' if '?' in note or note.startswith('No ') else 'reading'
        records.append(dict(q=q, note=note, links=[r[2] for r in rows[:2]], scope=scope))
    output.write_text(json.dumps(records, ensure_ascii=False))
    print(len(prompts), 'paired questions and', len(records)-len(prompts), 'exclusions verified')


if __name__ == '__main__':
    check(Path(sys.argv[1]), Path(sys.argv[2]))
