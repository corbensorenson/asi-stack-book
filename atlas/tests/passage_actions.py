"""Mechanical reach of development prompts. An address alone never establishes scope."""
import csv
import json
from pathlib import Path
import runpy
import sys


def readings(site,path=Path(__file__).with_suffix('.psv')):
    mod=runpy.run_path(str(site/'explore/lookup.py'))
    reader=mod['Reader'](str(site))
    index=reader.get('explore/seek.json')
    def actual(row):
        if row[3]=='Guide' and '#reading-' in row[2]:
            k=mod['visible_source'](row,index,{})
            width=index['landingBuckets']
            return reader.get('explore/landing/%02x.json'%(k%width))['rows'][k//width][2]
        return row[2]
    with path.open() as source:
        for target,q in csv.reader(source,delimiter='|'):
            results,note=reader.search(q)
            links=[actual(r) for r in results[:2]]
            yield (target,q,any(u.endswith('#'+target) for u in links),note,links)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sites',nargs='+',type=Path)
    parser.add_argument('--exercises',action='store_true')
    args=parser.parse_args()
    path=Path(__file__).with_name('exercise_choices.psv' if args.exercises else 'passage_actions.psv')
    runs=[list(readings(site,path)) for site in args.sites]
    groups=7 if args.exercises else 9
    assert all(len(rows)==3*groups and len({r[0] for r in rows})==groups for rows in runs)
    print(json.dumps([dict(total=len(rows),reached=sum(r[2] for r in rows),
                           missed=[j for j,r in enumerate(rows,1) if not r[2]]) for rows in runs]))
