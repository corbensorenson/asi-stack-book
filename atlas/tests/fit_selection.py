"""Reproduce the local passage selector using only frozen development records.

Training requires scikit-learn 1.6.1. The shipped selector uses integer trees
and requires no dependency. Inputs are private historical evaluation outputs.
The model sees numeric relevance signals and result kinds, never tokens, IDs,
URL fragments, topic names or reader data. Discard the last three panels in
the archive before fitting. Use a separate held-out replay for evaluation.
"""
import hashlib
import json
import math
from pathlib import Path
import runpy
import sys

PINS={
    'regression/legacy.json':'91b10d27ef2cb59741e68a292d92c26cc03adc69134fa225565af65b5b3d1d3e',
    'regression/development.json':'81623ee29bd4595397db4b3c391b9c99eeb52ef4a21d05e374f5863c421ffb42',
    'retired.json':'a788703f47d1284d5c916d27c8a97854cfab50f33672ba22bc0df5fb3df193e6',
}
PANELS=('hidden','reserve','sealed','first','second','third','transfer','fifth')
ACTIVITY='zip archive file files script pack bundle exercise lab interactive tool live practice click slider graph calculator adjust download offline run command browser implementation chart kit unpack install workbook'
SCALE=10000


def training(root):
    for file,digest in PINS.items():
        payload=(root/file).read_bytes()
        if hashlib.sha256(payload).hexdigest()!=digest:
            raise ValueError('Unregistered data '+file)
        data=json.loads(payload)
        if 'rows' in data:
            for i,row in enumerate(data['rows'],1):
                if row['g'] not in ('limit','ambiguous'):
                    yield Path(file).stem,i,row['q'],row['w']
        else:
            for row in data['cases']:
                if row['name'] in PANELS and row['group'] not in ('limit','ambiguous'):
                    yield row['name'],row['row'],row['q'],row['target']


def value(links,expected,guides):
    """Rank literal destinations ahead of focused and unopened guide material."""
    def hit(url):
        return any(s.replace(' ','-') in url for s in expected.split(' or '))
    if any(map(hit,links)):return 1.
    score=0.
    for link in links:
        base,_,fragment=link.partition('#')
        pages=guides.get(base,[])
        if fragment.startswith('reading-') and pages and hit(pages[int(fragment[8:])-1]):
            return .76
        if any(map(hit,pages)):score=.46
    return score


def measure(site,examples):
    module=runpy.run_path(str(site/'explore/lookup.py'))
    client=module['Reader'](str(site))
    guides={'/explore/guides/'+f.stem+'/':[s['url'] for s in json.loads(f.read_bytes())['sources']]
            for f in (site/'explore/guides').glob('*.json')}
    options=[]
    def record(policy,proposals):
        if policy['activity']!=ACTIVITY:raise ValueError('Action vocabulary changed')
        options.extend(proposals)
    client.choose_source=record
    # Reconstruct proposals at the original selector boundary. Later
    # presentation choices cannot be part of the selector's labels.
    client.match_sources=lambda rows,*_: rows
    width=client.get('explore/seek.json').get('landingBuckets',512)
    for name,index,q,target in examples:
        options.clear()
        rows,_=client.search(q)
        pair=[r[2]for r in rows[:2]]
        prior=value(pair,target,guides)
        offers=[]
        for k,slot,x in options:
            url=client.get('explore/landing/%02x.json'%(k%width))['rows'][k//width][2]
            after=value([url,pair[1-slot]],target,guides)
            offers.append((x,after,slot,url))
        yield name,index,prior,offers


def fit(measured):
    from sklearn.ensemble import GradientBoostingRegressor
    X=[];y=[]
    for _,_,prior,offers in measured:
        for x,after,_,_ in offers:
            X.append(x)
            y.append(after-prior)
    reg=GradientBoostingRegressor(n_estimators=25,max_depth=3,learning_rate=.14,
                                  min_samples_leaf=26,random_state=0).fit(X,y)

    def pack(tree,node=0):
        if tree.children_left[node]<0:
            return round(SCALE*reg.learning_rate*float(tree.value[node,0,0]))
        return [int(tree.feature[node]),math.floor(tree.threshold[node]),
                pack(tree,tree.children_left[node]),pack(tree,tree.children_right[node])]

    return dict(activity=ACTIVITY,bias=round(SCALE*float(reg.init_.constant_[0,0])),
                margin=400,protect=900,trees=[pack(m.tree_) for m, in reg.estimators_])


if __name__=='__main__':
    site,records=map(Path,sys.argv[1:])
    print(json.dumps(fit(measure(site,training(records))),separators=(',',':')))
