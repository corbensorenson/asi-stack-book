"""One development probe per named explanation and chart. No unseen credit."""
import csv
import json
from pathlib import Path
import runpy
import sys


def test(site):
    reader=runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))
    seek=reader.get('explore/seek.json')
    essay={r[2][2] for r in seek['architecture']}
    controls={r[2] for r in seek['activitiesIndex'] if r[2].startswith('/architecture/')}
    records=list(csv.DictReader(Path(__file__).with_suffix('.psv').open(),delimiter='|'))
    targets=['/architecture/index.html#'+r['goal'] for r in records]
    assert set(targets)==essay|controls and len(targets)==len(set(targets))
    for target,row in zip(targets,records):
        question=row['question']
        results,note=reader.search(question)
        links=[r[2] for r in results[:2]]
        assert target in links and len(links)==len(set(links)),(question,target,links)
        assert not note.startswith('No '),(question,note)
        yield dict(q=question,scope='comparison',note=note,links=links)


if __name__=='__main__':
    cases=list(test(Path(sys.argv[1])))
    if len(sys.argv)>2:
        Path(sys.argv[2]).write_text(json.dumps(cases))
    print(len(cases),'development requests reached the intended architecture destination')
