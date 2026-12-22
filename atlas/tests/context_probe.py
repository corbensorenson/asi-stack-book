"""Measure sensitivity to context on retired pipe-delimited question panels.

Usage: python3 atlas/tests/context_probe.py OLD_SITE NEW_SITE PANEL.psv > results.csv
Use only trusted local builds. This executes the file client from each directory.
The target check is a locator diagnostic. It awards no independent credit.
"""
import csv
from functools import lru_cache
import json
from pathlib import Path
import re
import runpy
import sys


def make_reader(site):
    reader=runpy.run_path(str(site/'explore/lookup.py'))['Reader'](str(site))
    reader.get=lru_cache(None)(reader.get)
    guides={'/explore/guides/'+p.stem+'/':[v['url'] for v in json.loads(p.read_bytes())['sources']]
            for p in (site/'explore/guides').glob('*.json')}

    def locate(query,target):
        links=[row[2] for row in reader.search(query)[0][:2]]
        opened=[]
        for link in links:
            page,_,pos=link.partition('#reading-')
            if page in guides and pos:
                if not pos.isdigit() or not 1<=int(pos)<=len(guides[page]):
                    raise ValueError('Unbound reading '+link)
                opened.append(guides[page][int(pos)-1])
        def hit(urls):
            return any(t.replace(' ','-') in u for t in target.split(' or ') for u in urls)
        return 'direct' if hit(links) else 'opened' if hit(opened) else 'miss'

    return locate


def variants(query):
    yield 'original',query
    yield 'suggestion','My teammate suggested starting with the architecture chapter. '+query
    pieces=re.split(r'(?<=[.!?])\s+',query)
    if len(pieces)>1:
        yield 'last sentence',pieces[-1]


def compare(old,new,panel,output):
    readers=list(map(make_reader,(old,new)))
    writer=csv.writer(output)
    writer.writerow(['row','topic','variant','before','after'])
    for i,line in enumerate(panel.read_text().splitlines()[1:],1):
        topic,query,target=line.split('|')
        if topic in ('limit','ambiguous'):continue
        if not query.strip() or not target.strip():raise ValueError(f'Empty case at {i}')
        for label,text in variants(query):
            results=['too long']*2 if len(text)>320 else [locate(text,target) for locate in readers]
            writer.writerow([i,topic,label,*results])


if __name__=='__main__':
    compare(*map(Path,sys.argv[1:]),sys.stdout)
