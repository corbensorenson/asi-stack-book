"""Reproduce the compact passage model from the pinned development export.

The export contains URL labels and derived features. Only integer relevance
features and binary labels enter fitting. Never include a prospective trial.
"""
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np
import sklearn
from sklearn.ensemble import HistGradientBoostingClassifier

DIGITS='0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_'
DIGEST='bc45b442010425b393a8b7ee9ea8676dcc52079def219f748877647db6280188'
PANELS=('hidden','reserve','sealed','first','second','third','transfer','fifth','sixth','seventh')


def examples(data):
    counts=dict.fromkeys(PANELS,0)
    for raw in data.splitlines():
        name,_,topic,target,_,options=json.loads(raw)
        if name not in counts:continue
        assert topic not in ('limit','ambiguous','fixed')
        counts[name]+=1
        for url,_,features in options:
            assert len(features)==41 and all(type(x)==int for x in features)
            yield features,int(any(t.replace(' ','-') in url for t in target.split(' or ')))
    assert set(counts.values())=={120}


def pack(forest):
    def triple(field,number):
        assert 0<=field<64 and 0<=number<4096
        return DIGITS[field]+DIGITS[number//64]+DIGITS[number%64]

    def tree(nodes,j=0):
        node=nodes[j]
        if node['is_leaf']:return triple(63,2048+round(512*node['value']))
        split=triple(node['feature_idx'],math.floor(node['num_threshold']))
        return split+tree(nodes,node['left'])+tree(nodes,node['right'])

    return dict(offset=round(forest._baseline_prediction[0,0]*512),
                nodes=''.join(tree(t.nodes) for t, in forest._predictors))


def fit(path):
    assert sklearn.__version__=='1.6.1'
    data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=DIGEST:raise ValueError('Wrong development data')
    x,y=zip(*examples(data))
    assert len(x)==31343
    reg=HistGradientBoostingClassifier(max_iter=48,max_leaf_nodes=7,learning_rate=.16,
        random_state=3,min_samples_leaf=34,l2_regularization=1.5,early_stopping=False)
    reg.fit(np.asarray(x),np.asarray(y))
    return pack(reg)


if __name__=='__main__':
    print(json.dumps(fit(Path(sys.argv[1])),separators=(',',':')))
