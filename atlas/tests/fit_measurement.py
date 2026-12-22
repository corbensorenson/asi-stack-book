"""Reproduce the search prior offline with scikit-learn 1.6.1.

Input is a private JSON list of [retired panel, query, requested outcome].
Never include a live evaluation. Only public words in three or more panels
can enter the integer table. No fitting or external calls at query time.
"""
from collections import defaultdict
import argparse
import re,json
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.multiclass import OneVsRestClassifier
def tokenize(q):return re.findall('[a-z]{2,}',q.lower())
def fit(site,records,c=1):
    terms=defaultdict(set)
    for name,q,label in records:
        for word in tokenize(q):terms[word].add(name)
    corpus=set()
    for section in json.loads((site/'search.json').read_bytes()):
        corpus.update(tokenize(section.get('text','')))
    terms=sorted(w for w,groups in terms.items() if len(groups)>=3 and w in corpus)
    x=CountVectorizer(vocabulary=terms,binary=True,token_pattern='[a-z]{2,}').transform([q for _,q,_ in records])
    model=OneVsRestClassifier(LogisticRegression(C=c,solver='liblinear',penalty='l1',random_state=0,max_iter=500))
    model.fit(x,[label for _,_,label in records])
    # Use integer weights in both runtimes.
    weights={}
    for label,e in zip(model.classes_,model.estimators_):
        w=np.rint(e.coef_[0]*8).astype(int)
        weights[str(label)]=[round(float(e.intercept_[0])*8),{term:int(n) for term,n in zip(terms,w) if n}]
    return weights


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('site',type=Path)
    parser.add_argument('records',type=Path)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    rows=json.loads(args.records.read_bytes())
    if not all(isinstance(row,list) and len(row)==3 and all(isinstance(x,str) and x.strip() for x in row) for row in rows):
        parser.error('Expected a list of complete labeled questions')
    if {row[2] for row in rows}!={'reading','participant','runtime','replication','universal'}:
        parser.error('Expected the five requested outcome classes')
    result=fit(args.site,rows)
    target=Path(__file__).resolve().parents[1]/'measurement-weights.json'
    if args.write:
        target.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
    elif result!=json.loads(target.read_bytes()):
        raise SystemExit('Search prior differs from the committed table')
    print(len(rows),'rows',len({row[0] for row in rows}),'groups',sum(len(v[1]) for v in result.values()),'nonzero weights')
