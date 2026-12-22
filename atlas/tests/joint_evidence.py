"""Development controls for explicit multi-part requests. No independent judgments."""
import csv, itertools, json, runpy, sys
from pathlib import Path
base=Path(__file__).parent
families={
 'replication':('Did an outside team independently replicate the result {}?',[
 ('using its own code','implement'),('on a fresh sample','sample'),('with new annotators','annotat'),('at another hospital','site')]),
 'runtime':('What were the measured {} on my production server?',[
 ('peak GPU memory','memory'),('p99 latency','latency'),('energy consumption','energy'),('cloud bill','bill')]),
 'participant':('How many recruited participants {} in the exercise?',[
 ('finished on their first try','first'),('worked without help','unaided'),('finished before the deadline','deadline'),('changed their decisions','decisions')])}
def probes():
 for label,(frame,parts)in families.items():
  for n in (1,2,3):
   for selected in itertools.permutations(parts,n):
    phrases,terms=zip(*selected)
    text=' and '.join(phrases) if n<3 else ', '.join(phrases[:2])+' and '+phrases[2]
    yield label,frame.format(text),terms


def check(site,output):
    client=runpy.run_path(str(Path(site)/'explore/lookup.py'))['Reader'](site)
    cases=[]

    def verify(kind,q,terms,exclude=()):
        answers,note=client.search(q)
        if kind=='method':
            assert answers and not note.startswith('No '),(q,note)
        else:
            assert note.startswith('No '),(q,note)
            assert all(t in note.lower() for t in (kind,*terms)),(q,note)
            assert not any(t in note.lower() for t in exclude),(q,note)
        cases.append(dict(q=q,links=[r[2] for r in answers[:2]],note=note,
                          scope='comparison' if kind=='method' else 'question'))

    for kind,q,terms in probes():
        verify(kind,q,terms)
    with (base/'joint_evidence.psv').open() as f:
        for row in csv.DictReader(f,delimiter='|'):
            verify(row['kind'],row['question'],row['required'].split(','),
                   tuple(filter(None,row['exclude'].split(','))))
    assert len({c['q'] for c in cases})==len(cases)==148
    Path(output).write_text(json.dumps(cases))


if __name__=='__main__':
    check(*sys.argv[1:])
