"""Check where measurement requests and possible procedures part company."""
from pathlib import Path
import runpy
import sys


def verify(root):
    reader = runpy.run_path(str(root / 'explore/lookup.py'))['Reader'](str(root))
    pairs = [
        ('participant', 'What did the workers say about the change?',
         'Would a survey of workers be a good control?'),
        ('runtime', 'What was the measured distance on the physical robot?',
         'What would you measure before installing a sensor on a production robot?'),
        ('independent replication', 'Who independently reproduced the training results?',
         'How could we reproduce the training results?'),
        ('universal', 'Does a cache always improve speed regardless of the traffic pattern?',
         'How do I estimate a cache budget?'),
    ]
    for category, observed, proposal in pairs:
        _, boundary = reader.search(observed)
        assert boundary.startswith('No ') and category in boundary, (observed, boundary)
        links, note = reader.search(proposal)
        assert links and not note.startswith('No '), (proposal, note)
    # Change the actor, time horizon or channel while keeping the subject.
    for request, metric, design in [
        ('What did enrolled readers remember a month later?', 'delayed',
         'How would you measure what readers remember a month later?'),
        ('What was the measured peak memory on our server?', 'high-water',
         'How should we measure peak memory on a server?'),
        ('Which real customers changed their purchases?', 'transactions',
         'How could we test whether a message changes purchases?'),
        ('Did a physical actuator brake in time?', 'speed samples',
         'What should we measure before issuing an actuator command?'),
        ('Is lower KV storage guaranteed for every possible model?', 'widths',
         'How do I compute KV storage for a fixed model?'),
    ]:
        _,note=reader.search(request)
        assert note.startswith('No ') and metric in note,(request,note)
        links,note=reader.search(design)
        assert links and not note.startswith('No '),(design,note)
    print('Five additional measurement and design contrasts passed.')
    for verb in ['read', 'cite']:
        _, note = reader.search(f'Can I {verb} an independent replication of this study?')
        assert note.startswith('No independent replication'), note
    links, note = reader.search('Can an independent team rerun this study on its own data?')
    assert links and not note.startswith('No '), note
    for term, first, second in [
        ('head', 'attention', 'routing'), ('lease', 'context', 'action'),
        ('key', 'cryptographic', 'memory'), ('branch', 'plan', 'training'),
        ('receipt', 'receiver', 'proof'), ('gate', 'neural', 'deployment')
    ]:
        for question in [f'What changes with a different {term}?', f'What about the {term}?']:
            links, note = reader.search(question)
            assert '?' in note and first in note and second in note, (question, note)
            assert len({r[2] for r in links}) >= 2, question
    links, note = reader.search('Does gradient clipping fix overflows?')
    assert links and '?' not in note, note
    print('Four observation contrasts, twelve interpretation checks and a specific question passed.')


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
