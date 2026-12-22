"""Mechanical reach of development prompts. An address alone never establishes scope."""
import csv
import json
from pathlib import Path
import runpy
import sys


def readings(site):
    mod=runpy.run_path(str(site/'explore/lookup.py'))
    reader=mod['Reader'](str(site))
    index=reader.get('explore/seek.json')
    def actual(row):
        if row[3]=='Guide' and '#reading-' in row[2]:
            k=mod['visible_source'](row,index,{})
            width=index['landingBuckets']
            return reader.get('explore/landing/%02x.json'%(k%width))['rows'][k//width][2]
        return row[2]
    path=Path(__file__).with_suffix('.psv')
    with path.open() as source:
        for target,q in csv.reader(source,delimiter='|'):
            results,note=reader.search(q)
            links=[actual(r) for r in results[:2]]
            yield (target,q,any(u.endswith('#'+target) for u in links),note,links)


if __name__=='__main__':
    runs=[list(readings(Path(site))) for site in sys.argv[1:]]
    if not runs:raise SystemExit('Supply one or more trusted local editions')
    assert all(len(rows)==27 and len({r[0] for r in rows})==9 for rows in runs)
    print(json.dumps([dict(total=len(rows),reached=sum(r[2] for r in rows),
                           missed=[j for j,r in enumerate(rows,1) if not r[2]]) for rows in runs]))
