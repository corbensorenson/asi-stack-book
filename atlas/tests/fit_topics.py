"""Fit an optional topic prior from released development data, never from live queries.

Only published group labels are read as labels. Destinations, behavioral results,
limits, ambiguities, rarities and the current blinded panel are excluded. A topic
can nominate a second reading. It cannot supply an answer or establish evidence.
"""
import collections
import hashlib
import json
import math
import re
import unicodedata
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lexicon import STOP, stem


def terms(text):
    # Reproduce the six-panel fit with its original alphanumeric tokenizer.
    # Separating digits in the passage index must not refit the topic prior.
    tokens=re.findall(r'[^\W_]+',unicodedata.normalize('NFKD',text.lower()))
    return [stem(t) for t in tokens if t not in STOP and len(t)>2]


TOPICS=('access','effects','takeover','start','measurement','architecture','revision',
        'evidence','training','proof','plan','review')
LABELS=('rail|rail accessibility','payment|payment retry|reply','removal|withdrawal|withdrawal of a model|withdraw',
        'practice|exercises|obtaining practical exercises','value|information|value of information',
        'model|architecture|model architecture','memory|correcting memory','methods|research methods|research',
        'training','proof|proofs','planning','oversight')
LABEL={k:j for j,line in enumerate(LABELS) for k in line.split('|')}
RETIRED={
    'bab870cb3883ec7bf9a5b6df4250639a7800e54d39268b9e556214c0447bfe77',
    '9cfa7c12e108360c189e57e438334547826ea77e987796aa59e5efd99eeef4b3',
    '5fdb0f1179374588c99df24ea8d5c5296fca24dda19c414df981e633bebcab69',
    '1908b0ede46d40df503db4cc083df589755ce7c76c8067f618765e40c3ead25c',
    '8769e310f4d5f2dc6cf589331c003defc4c657dcfc9f2ebffe5c033a7ead9424',
    'eec2ae33151a24b95367b88181b1419c2296e206276aa5cea83ed52b19620cb8',
}

def questions(p):
    if hashlib.sha256(p.read_bytes()).hexdigest() not in RETIRED:
        raise ValueError('Not a registered retired panel')
    cases=[]
    for row in p.read_text().splitlines()[1:]:
        group,text,_=row.split('|')
        if group not in ('limit','ambiguous'):cases.append((LABEL[group],set(terms(text))))
    if collections.Counter(x for x,_ in cases)!=dict.fromkeys(range(len(TOPICS)),10):
        raise ValueError('Need ten examples per topic in each released panel')
    return cases

def fit(panels):
    # Independent questions in at least two panels must support a word.
    counts=collections.defaultdict(collections.Counter)
    panels_seen=collections.defaultdict(set)
    for n,panel in enumerate(panels):
        for j,q in panel:
            for t in q:
                if t.isascii() and t.isalpha():
                    counts[t][j]+=1
                    panels_seen[t].add(n)
    model={}
    for t,row in counts.items():
        if len(panels_seen[t])<2:continue
        prior=sum(row.values())/len(TOPICS)
        weights=[]
        for j,v in sorted(row.items()):
            ratio=(v+.5)/(prior+.5)
            if ratio>1.6:weights.extend([j,round(2*math.log(ratio)*math.log(1+v))])
        if weights:model[t]=weights
    return model

def predict(model,q):
    scores=[0]*len(TOPICS)
    for t in q:
        weights=model.get(t,())
        for j,w in zip(weights[::2],weights[1::2]):scores[j]+=w
    order=sorted(range(len(scores)),key=lambda j:-scores[j])
    a,b=order[:2]
    return a if scores[a]>=9 and scores[a]-scores[b]>=4 else None

def build(files):
    if len(files)!=len(RETIRED) or len(set(x.read_bytes() for x in files))!=len(files):
        raise ValueError('Require each released panel exactly once')
    panels=list(map(questions,files))
    for n,held in enumerate(panels):
        model=fit(panels[:n]+panels[n+1:])
        predictions=[(j,predict(model,q)) for j,q in held]
        answered=[(j,k) for j,k in predictions if k is not None]
        print(n+1,len(held),len(answered),sum(j==k for j,k in answered))
    return dict(domains=TOPICS,weights=fit(panels))

if __name__=='__main__':
    output,*files=map(Path,sys.argv[1:])
    output.write_text(json.dumps(build(files),sort_keys=True,separators=(',',':'))+'\n')
