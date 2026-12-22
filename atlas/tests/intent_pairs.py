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
