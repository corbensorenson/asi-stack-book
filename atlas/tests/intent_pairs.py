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
    for question, expected in [
        ('Was the battery drain measured on my device?', 'joules'),
        ('Did attendees report greater confidence?', 'self-reports'),
        ('Which external team independently replicated the experiment on identical inputs?', 'same inputs'),
        ('Did anyone independently repeat the experiment on a fresh sample?', 'new sample'),
    ]:
        _, note = reader.search(question)
        assert note.startswith('No ') and expected in note, (question,note)
    for request in ['Have you measured latency on my own computer?',
                    'Did another team run the parity training experiment independently?']:
        links,note=reader.search(request)
        assert not links and note.startswith('No '), (request,links,note)
    results,note=reader.search('How much staff time did the caller save by reducing gateway requests?')
    assert note.startswith('No runtime') and 'operator time' in note, note
    assert results[0][2].endswith('#receiver-break-even')
    assert '192' in reader.open(results[0])['excerpt']
    for question in ['What happens when every candidate in a batch earns zero reward?',
                     'How should we measure battery drain on a new device?']:
        links,note=reader.search(question)
        assert links and not note.startswith('No '), (question,note)
    for question, first, second in [
        ('Can we approve this?', 'action', 'editorial'),
        ('Which ticket?', 'train', 'token'),
        ('Which routing?', 'tokens', 'model'),
        ('Which budget?', 'spend', 'compute')
    ]:
        links,note=reader.search(question)
        assert first in note and second in note and len(links)>=2,(question,note)
    for question, required, forbidden in [
        ('Will adding moves always generalize on every possible rail route?', 'sums ignore order', 'fare'),
        ('Does the booking rule always work for every possible reservation?', 'fare', 'sums ignore order'),
        ('Did actual users succeed on their first attempt without help?', 'first-attempt', 'delayed'),
        ('What was the median time participants spent solving the task unaided?', 'timings', 'delayed'),
        ('What was the observed uptime of a public service?', 'availability', 'training'),
        ('Does a proof guarantee that every future adapter will enforce permissions?', 'refine', 'latency'),
    ]:
        _, note=reader.search(question)
        assert note.startswith('No ') and required in note.lower() and forbidden not in note.lower(), (question,note)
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
