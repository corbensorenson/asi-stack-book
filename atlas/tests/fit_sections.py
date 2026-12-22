"""Fit section centroids using only registered retired panels and public book words.

Input rows are private [query, destination] pairs in panel order. Never pass the
active evaluation. The build consumes the aggregate export, not the examples.
"""
import collections
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import lexicon


def fit(site,panels):
    read=lambda p:json.loads(p.read_bytes())
    index=site/'explore'
    public={w for f in (index/'terms').glob('*.json') for w in read(f)['entries']}
    destinations={r[2].lstrip('/'):r[0] for f in (index/'landing').glob('*.json')
                  for r in read(f)['rows'] if r[3]=='Passage'}
    examples=[]
    documents=collections.Counter()
    for panel in panels:
        if len(panel)!=120:raise ValueError('Need 120 answerable rows per panel')
        for query,address in panel:
            terms=list(dict.fromkeys(lexicon.terms(query)))[:12]
            targets={destinations[a] for v in address.split(' or ')
                     if (a:=v.lstrip('/')) in destinations}
            examples.append((terms,targets))
            documents.update(terms)
    idf={t:1+math.log((1+len(examples))/(1+n)) for t,n in documents.items() if n>=2 and t in public}
    vectors=collections.defaultdict(collections.Counter)
    support=collections.defaultdict(set)
    for j,(terms,targets) in enumerate(examples):
        length=math.sqrt(sum(idf[t]**2 for t in terms if t in idf))
        for key in targets:
            for t in terms:
                if t in idf:
                    vectors[key][t]+=idf[t]/length
                    support[key,t].add(j//120)
    weights={}
    for key,vector in vectors.items():
        length=math.sqrt(sum(v*v for v in vector.values()))
        # Leave out even a public word if only one panel tied it to this section.
        weights[key]={t:round(256*idf[t]*v/length) for t,v in vector.items()
                      if len(support[key,t])>=2}
    return {key:v for key,v in weights.items() if v}


def pins(panels):
    return [hashlib.sha256(json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
            for rows in panels]


if __name__=='__main__':
    book,path=map(Path,sys.argv[1:])
    panels=json.loads(path.read_bytes())
    stored=json.loads((ROOT/'sections.json').read_bytes())
    if pins(panels)!=stored['retired']:raise ValueError('Not the registered development inputs')
    assert stored['weights']==fit(book,panels)
    print(len(panels),'retired panels and',len(stored['weights']),'section profiles reproduced')
