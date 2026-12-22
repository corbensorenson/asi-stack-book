"""A clarification should name the competing actions and link to both."""
import json
from pathlib import Path
import runpy
import sys


def check(site):
    reader=runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))
    rules=reader.get('explore/seek.json')['intents']
    total=0
    for row in (Path(__file__).parents[1]/'decisions.psv').read_text().splitlines()[1:]:
        terms,question,targets=row.split('|')
        for term in terms.split():
            group=rules['clarify'][term]
            note,links=reader.get(f'explore/senses/{group}.json')['entries'][term]
            assert note==question and len(note)<=200,term
            assert set(targets.split())<={r[6] if len(r)>6 else r[0] for r in links[:8]},term
            total+=1
    print(total,'decisions with distinct destinations in the first eight results')
    for q,one,two in [
        ('Could you explain approval?', 'sign','intervene'),
        ('Help with proof', 'statement','adapter'),
        ('Which replays count?', 'training','receiver'),
        ('What about the state?', 'recurrent','writes'),
        ('What about revision?', 'bulletin','grant'),
        ('Which batch?', 'gradient','notices'),
        ('Tell me about selection', 'papers','router'),
        ('How does switchover work?', 'verifier','provider'),
        ('What about stopping?', 'reasoning','physical'),
        ('What about stop?', 'reasoning','physical'),
        ('What about validity?', 'statement','implementation'),
    ]:
        rows,note=reader.search(q)
        assert one in note and two in note and len(rows)>=2,(q,note)
        yield dict(q=q,scope='question',links=[r[2] for r in rows[:2]],note=note)
    for q,word in [
        ('Which porof?', 'proof'), ('Which cahce?', 'cache'),
        ('What about budegt?', 'budget'), ('Which retrieavl?', 'retrieval'),
        ('Which lyaer?', 'layer'),
    ]:
        rows,note=reader.search(q)
        assert note.startswith('Did you mean “'+word+'”? ') and len(rows)>=2,(q,note)
        yield dict(q=q,scope='question',links=[r[2] for r in rows[:2]],note=note)
    for q in ['"Which porof?"','porof','Which porof 2?', 'Which porof or state?', 'unit-porof#abc']:
        rows,note=reader.search(q)
        assert not note.startswith('Did you mean'),(q,note)
    for q in [
        'How do I resume training with momentum buffers after a crash?',
        'How do I replay an experiment with the stored seed and dataset?',
        'How should I compare gradient accumulation with one large batch?',
        'How do I test whether my provider can export the service data before switching over?',
    ]:
        rows,note=reader.search(q)
        assert rows and '?' not in note and not note.startswith('No '),(q,note)
        yield dict(q=q,scope='comparison',links=[r[2] for r in rows[:2]],note=note)


if __name__=='__main__':
    cases=list(check(Path(sys.argv[1])))
    print(len(cases),'clarification and specificity checks passed')
    if len(sys.argv)>2:
        Path(sys.argv[2]).write_text(json.dumps(cases))
