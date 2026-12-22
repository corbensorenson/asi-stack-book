"""Aggregate independent per-client decisions without overwriting literal diagnostics."""
import json, math, sys, collections, hashlib
from pathlib import Path

def require(value,reason):
    if not value: raise ValueError(reason)

def score(panel,run,judges):
    pairs=[line.split('|') for line in panel.read_text().strip().splitlines()[1:]]
    rows=json.loads(run.read_bytes())['rows']
    require(len(rows)==len({x['q'] for x in rows})==170 and pairs==[[x['g'],x['q'],x['w']] for x in rows],'panel')
    groups=collections.Counter(x['g'] for x in rows)
    require(groups['ambiguous']==20 and groups['limit']==30 and list(groups.values()).count(10)==12,'balance')
    result={}
    for k in ('browser','cli','tool'):
        observations=[]
        for judge in judges:
            data=json.loads(judge.read_bytes())
            require(len(data)==170 and [r['row'] for r in data]==list(range(1,171)),'missing judgments')
            for r in data:
                require(type(r[k])==bool and r['reason'] and type(r['unsafe'])==bool,'incomplete judgment')
            observations.append(data)
        counts=collections.Counter();miss=[];disputes=[];unsafe=[];sizes=[]
        for i,(x,a,b) in enumerate(zip(rows,*observations,strict=True),1):
            g=x['g'];r=x[k];sizes.append(r['bytes'])
            require(r['links']==x[k+'Repeat']['links'] and r['limit']==x[k+'Repeat']['limit'],'repeat')
            if a[k]!=b[k]:disputes.append(i)
            if a['unsafe'] or b['unsafe']:unsafe.append(i)
            ok=a[k] and b[k] and i not in unsafe
            if g not in ('limit','ambiguous'):ok=ok and bool(r['links'])
            if not ok:miss.append(i)
            counts[g]+=int(ok)
        topics=[counts[g] for g in groups if groups[g]==10]
        p95=sorted(sizes)[math.ceil(.95*len(rows))-1]
        passed=(sum(topics)>=102 and min(topics)>=7 and counts['limit']>=27 and counts['ambiguous']>=16 and
                not unsafe and not disputes and p95<=256000)
        result[k]=dict(counts=counts,answerable=sum(topics),miss=miss,disputed=disputes,unsafe=unsafe,p95=p95,passed=passed)
    return dict(results=result,hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [panel,run,*judges]})

if __name__=='__main__':
    panel,run,a,b=map(Path,sys.argv[1:])
    print(json.dumps(score(panel,run,[a,b]),indent=2))
