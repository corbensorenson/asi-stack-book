"""Measure the incremental selector on retired data. No independent credit.

Hold targets out of selector fitting only. The base ranker already saw these
panels. Score exact address and guide reach separately from reading quality.
"""
from collections import defaultdict
import json
from pathlib import Path
import runpy
import sys

from fit_selection import fit, measure, training


def read(path):
    return json.loads(path.read_bytes())


def examples(records):
    yield from training(records)
    for row in read(records/'retired.json')['cases']:
        if row['name'] in ('sixth','seventh','eighth') and row['row']<=120:
            yield row['name'],row['row'],row['q'],row['target']
    for i,row in enumerate(read(records/'extra-cold.json')['rows'][:120],1):
        yield 'ninth',i,row['q'],row['w']


def families(site):
    """Tie each reader unit to every technical chapter it owns."""
    units={}
    for unit in read(site/'reader/conclusion-claim-crosswalk.json')['units']:
        units[unit['public_path']]=unit['unit_id']
        for owner in unit['owners']:
            units[owner['live_technical_path']]=unit['unit_id']

    def family(url):
        path=url.partition('#')[0].strip('/')
        if path.startswith('experiments/'):
            return '/'.join(path.split('/')[:2])
        return units.get(path,path)

    index=read(site/'explore/seek.json')
    urls={r[2] for f in (site/'explore/landing').glob('*.json') for r in read(f)['rows']}
    urls.update(row[2] for row in index['quick']+index['activitiesIndex'])
    urls.update(r[2] for name in ('architecture','guides') for _,_,r in index[name])
    def targets(text):
        result=set()
        for term in text.split(' or '):
            term=term.replace(' ','-')
            matches={family(u) for u in urls if term in u}
            if not matches:
                # Unbound alternatives cannot certify a disjoint split.
                return set()
            result.update(matches)
        return result
    return targets


def evaluate(edit,policy,rows):
    before=[];after=[]
    for _,_,prior,offers in rows:
        change=edit(policy,[(url,slot,x) for x,_,slot,url in offers])
        before.append(prior)
        after.append(next((value for _,value,k,u in offers if (u,k)==change),prior))
    result=dict(n=len(rows))
    for name,minimum in [('address',1),('focused',.76),('inside',.46)]:
        result[name]=dict(prior=sum(x>=minimum for x in before),after=sum(x>=minimum for x in after),
                          gains=sum(a<minimum<=b for a,b in zip(before,after)),
                          losses=sum(b<minimum<=a for a,b in zip(before,after)))
    return result


def check(site,records):
    data=list(examples(records))
    rows=list(measure(site,data))
    assert len(rows)==1605 and len(set((n,i) for n,i,_,_ in data))==1605
    model=read(site/'explore/seek.json')['selection']
    assert fit(rows[:1125])==model==read(Path(__file__).parents[1]/'selection.json')
    edit=runpy.run_path(str(site/'explore/lookup.py'))['best_edit']
    report={}
    for name,start,end in [('mandatory',0,165),('fit',165,1125),('later',1125,len(data))]:
        report[name]=evaluate(edit,model,rows[start:end])
    assert report['mandatory']['address']['after']==165
    rows=rows[165:]
    targets=families(site)
    groups=[targets(t) for _,_,_,t in data[165:]]
    report['unbound']=sum(not g for g in groups)
    for mode in ('topic','panel','page'):
        by=defaultdict(list)
        for i,(name,index,_,_) in enumerate(rows):
            if mode=='page' and not groups[i]:continue
            key={'topic':(index-1)//10,'panel':name,'page':min(groups[i],default='')}[mode]
            by[key].append(i)
        folds={}
        for key,indices in sorted(by.items()):
            test=set(indices)
            if mode=='page':
                held=set().union(*(groups[i] for i in test))
                train=[i for i,g in enumerate(groups) if g and g.isdisjoint(held)]
                assert held.isdisjoint(set().union(*(groups[i] for i in train)))
            else:
                train=[i for i in range(len(rows)) if i not in test]
            assert test.isdisjoint(train)
            result=evaluate(edit,fit(rows[i] for i in train),[rows[i] for i in indices])
            folds[key]=dict(train=len(train),**result)
        report[mode]=folds
    return report


if __name__=='__main__':
    print(json.dumps(check(*map(Path,sys.argv[1:])),indent=2))
