"""Regression probes written for development. Never include in an unseen score."""
from pathlib import Path
import csv
import json
import runpy
import sys


def cases(site):
    client=runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))
    for row in csv.DictReader(Path(__file__).with_suffix('.psv').open(),delimiter='|'):
        for purpose in ['question','comparison']:
            q=row[purpose]
            rows,note=client.search(q)
            if purpose=='question':
                assert note.startswith('No ') and row['kind'] in note,(q,note)
                assert row['needed'] in note.lower(),(q,note)
            else:
                assert rows and not note.startswith('No '),(q,note)
            yield dict(q=q,scope=purpose,note=note,links=[r[2] for r in rows[:2]])


if __name__=='__main__':
    records=list(cases(Path(sys.argv[1])))
    assert len({r['q'] for r in records})==len(records)==48
    if len(sys.argv)>2:
        Path(sys.argv[2]).write_text(json.dumps(records,ensure_ascii=False))
    print('24 measurement and design pairs passed locally.')
