"""Paired provenance replay, occupancy bounds and isolated deployment clocks."""
import json
import math
from pathlib import Path
import resource
import statistics
import subprocess
import sys
import time
from certified_counts import CertifiedPredictor
from versioned_memory import Memory, Policy
from indexed_store import IndexedMemory

HERE=Path(__file__).resolve().parent
OUT=HERE/'circle-round'
QUESTIONS=('Who holds the key','Who previously held the key','Where is the key kept','Where is Mira','Who holds the ring')
ARMS={'deque':Memory,'ring':IndexedMemory}

def name(i):
    letters=''
    while True:
        letters+=chr(97+i%26)
        i=i//26
        if not i:
            return 'Z'+letters

def stream(n,kind):
    for i in range(n):
        yield 'No one claimed the key'
        if i%17==1:
            yield 'Mira has the key '+'é'*130
        if kind=='hot':
            yield ('Mira' if i%2 else 'Jo')+' has the key'
        elif i==0:
            yield 'Mira entered the library'
        elif i==n-1:
            yield 'Mira has the key'
        elif kind=='distinct':
            yield name(i)+' entered the garden'
        else:
            yield ('Jo has the key','Mira holds the ring','Jo entered the kitchen',name(i)+' entered the garden')[i%4]

def reference(log,policy,q):
    intent=policy.decide(q,True)
    evidence=[]
    def read(key,rel,previous=False):
        hits=[r for r in log if r[:2]==(key,rel)]
        if len(hits)<=int(previous):
            return None
        _,_,v,event,start,end=hits[-1-int(previous)]
        evidence.append((event,start,end))
        return v
    if not intent:
        return None,evidence
    op,k=intent
    if op=='person':
        return read(k,'place'),evidence
    v=read(k,'holder',op=='prior')
    if op=='where' and v is not None:
        v=read(v,'place')
    return v,evidence

def compare(texts,queries,policy):
    texts=list(texts)
    stores=[cls(policy) for cls in ARMS.values()]
    log=[];source=bytearray();admitted=0
    for event,s in enumerate(texts,1):
        start=len(source);raw=s.encode()
        source.extend(raw+b'. ')
        fact=policy.decide(s)
        if fact and len(raw)<=256:
            admitted+=1
            log=(log+[(*fact,event,start,start+len(raw))])[-64:]
        for m in stores:
            m.ingest(s,start)
            assert m.event==event
    metrics={a:[0,0] for a in ARMS}
    answers=[]
    for q in queries:
        val,ev=reference(log,policy,q)
        for a,m in zip(ARMS,stores):
            assert m.answer(q)==val and m.evidence==ev and m.reads==len(ev)<=2
            metrics[a][0]+=m.scanned;metrics[a][1]+=m.reads
            for source_event,begin,end in m.evidence:
                assert source[begin:end]==texts[source_event-1].encode()
        answers.append(dict(question=q,value=val,evidence=ev))
    r=stores[1].records
    assert sum(map(len,r.history.values()))==len(log) and len(r.history)<=64
    return dict(admitted=admitted,metrics=metrics,answers=answers)

def index_bytes(r):
    # Exclusive overhead, deduplicate references, exclude the shared payload graph.
    seen={id(rec) for rec in r.slots if rec}
    for key in r.history:
        seen.update(map(id,key))
    def size(obj):
        if id(obj) in seen:
            return 0
        seen.add(id(obj));n=sys.getsizeof(obj)
        if isinstance(obj,dict):
            return n+sum(size(k)+size(v) for k,v in obj.items())
        if isinstance(obj,(list,tuple)):
            return n+sum(size(v) for v in obj)
        return n
    return sys.getsizeof(r)+size(vars(r))

def verify():
    from update_policy_race import cases
    counts={}
    for label,policy in [('rules',Policy()),('learned',Policy(HERE/'update-round/policy.json'))]:
        n=correct=0
        for _,story,q,ans,_ in cases():
            out=compare([text for text,_ in story],[q],policy)
            n+=1;correct+=out['answers'][0]['value']==ans
        counts[label]=dict(n=n,correct=correct)
    stress={}
    for n in (63,64,65,513):
        for kind in ('hot','distinct','mixed'):
            questions=list(QUESTIONS)+['Where is '+name(i) for i in (1,2,n-2)]
            out=compare(stream(n,kind),questions,Policy())
            assert out['admitted']==n
            stress[f'{n}-{kind}']=out
    m=IndexedMemory(Policy())
    m.ingest('Mira has the key',0)
    old=m.records.history['key','holder'][0]
    for i in range(1,65):
        m.ingest('Nobody claimed the coin',2*i)
        m.ingest(name(i)+' entered the garden',2*i+1)
    r=m.records
    assert r.resolve(old) is None
    witness=dict(slot=old[0],old_event=1,new_event=r.slots[old[0]].event,old_resolves=False,new_value=r.slots[old[0]].value)
    bounds=[]
    for i in range(1,100001):
        m.ingest(name(i)+' entered the garden',i)
        assert len(r.history)<=64
        if i in (64,512,4096,100000):
            handles=sum(map(len,r.history.values()))
            assert handles==64
            bounds.append(dict(churn=i,keys=len(r.history),handles=handles,exclusive_index_bytes=index_bytes(r)))
    return dict(existing=counts,streams=stress,stale=witness,bounds=bounds)

def q95(samples):
    return sorted(samples)[math.ceil(.95*len(samples))-1]

def worker(arm):
    model=CertifiedPredictor(HERE/'update-round/counts.bin')
    model.generate(b'An ordinary story',32)
    policy=Policy()
    cls=ARMS[arm]
    def build(lines):
        m=cls(policy);pos=0
        for line in lines:
            m.ingest(line,pos);pos+=len(line.encode())+2
        return m
    lines=list(stream(64,'mixed'))
    for _ in range(5):
        build(lines)
    elapsed=[]
    for _ in range(120):
        t=time.perf_counter_ns();m=build(lines);elapsed.append(time.perf_counter_ns()-t)
    report={'build_64_p95_us':q95(elapsed)/1000}
    for n in (3,64):
        m=build(list(stream(n,'mixed')))
        ts=[];meta=payload=0
        for i in range(3050):
            t=time.perf_counter_ns();m.answer(QUESTIONS[i%5]);dt=time.perf_counter_ns()-t
            if i>=50:
                ts.append(dt);meta+=m.scanned;payload+=m.reads
        report[f'read_{n}']={'p95_us':q95(ts)/1000,'metadata':meta,'payload':payload,'queries':len(ts)}
    ts=[]
    for i in range(3050):
        s=('Mira has the key','Jo has the key',name(i)+' entered the library','Jo holds the coin')[i%4]
        t=time.perf_counter_ns();m.ingest(s,i*64);dt=time.perf_counter_ns()-t
        if i>=50:
            ts.append(dt)
    report['write_p95_us']=q95(ts)/1000
    report['peak_bytes']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    paths=['versioned_memory.py','certified_counts.py','byte_copy.py','random_access_counts.py','update-round/counts.bin']
    if arm=='ring':
        paths.append('indexed_store.py')
    report['project_bytes']=sum((HERE/p).stat().st_size for p in paths)
    return report

if __name__=='__main__':
    if len(sys.argv)>1:
        print(json.dumps(worker(sys.argv[1])))
    else:
        result=verify();workers={a:[] for a in ARMS}
        for i in range(5):
            for a in (list(ARMS) if i%2==0 else list(ARMS)[::-1]):
                workers[a].append(json.loads(subprocess.check_output([sys.executable,__file__,a])))
        result['workers']=workers
        (OUT/'memory.json').write_text(json.dumps(result,indent=1))
