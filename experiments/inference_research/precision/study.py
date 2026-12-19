"""Finite population study. Per-case rows store label, rounded, original and switch mask."""
from pathlib import Path
import gzip
import hashlib
import json
import random
import sys
import numpy as np
import torch
from data import check
from fit import SEEDS, positions, speeches, train, project, grid
from independent import reference, clean, recount
from rank import features, norms, choices, measure, NAMES, BASE, TRIAL

HERE = Path(__file__).resolve().parent


def verify(file):
    for line in (HERE/file).read_text().splitlines():
        sha,path = line.split("  ")
        check(hashlib.sha256((HERE/path).read_bytes()).hexdigest()==sha,"registration "+path)


def controls():
    raw = b"  AbC!_dEFGhijklmN  "
    check(positions(raw).tolist()==[clean(raw)[i:i+13] for i in range(3)],"alignment")
    check(np.array_equal(grid(np.array([[0.,0.],[.5,3.]])),[[0.,0.],[0.,3.]]),"grid")
    lo = np.zeros(2000,dtype=int)
    hi = lo.copy()
    y = lo.copy()
    y[0] = 1
    hi[:3] = [1,1,2]
    y[2] = 1
    for i,delta in enumerate((1,-1,0)):
        mask = np.zeros(len(y),bool)
        mask[i] = True
        results = measure(lo,hi,y,{"injected":mask})
        check(results==recount(lo,hi,y,{"injected":mask}),"calibration")
        check(results["injected"]["correct"]-results["rounded"]["correct"]==delta,"injection")
    zeros = np.zeros((10,2))
    check(all(np.isfinite(x).all() for x in features(zeros,zeros,norms(zeros)).values()),"zeros")
    x = np.zeros(10,dtype=int)
    h = x.copy()
    h[:2] = 1
    gap = np.full((10,2),[3.,0.])
    gap[0,0] = 1
    signal = features(np.array([[1.],[5.]]+[[.1]]*8),gap,np.ones((2,2)))
    for i in (0,1):
        target = x.copy()
        target[i] = 1
        masks = choices(signal,x,h,target,1,1)
        scores = measure(x,h,target,masks)
        check(scores["one"]["correct"]-scores["gap"]["correct"]==(-2,2)[i],"direction")
        check(scores["oracle"]["correct"]==10,"oracle")
    ties = choices(features(zeros,zeros,norms(zeros)),x,x,x,1,1)
    check(all(v.sum()==1 and v[0] for k,v in ties.items() if k!="random"),"ties")


def score_case(net,cases,raw,seed,year):
    hidden,w,b,high,low = project(net,cases)
    labels = cases[:,12].numpy()
    ref = reference(raw,hidden,w,b,seed,year)
    high_ids = high.argmax(axis=1)
    low_ids = low.argmax(axis=1)
    check(labels.tolist()==ref[0] and low_ids.tolist()==ref[1] and high_ids.tolist()==ref[2],"predictions")
    signals = features(hidden,low,norms(w))
    check(all(np.isfinite(s).all() for s in signals.values()),"finite scores")
    masks = choices(signals,low_ids,high_ids,labels,seed,year)
    for key,m in masks.items():
        check(m.sum()==len(labels)//10 and m.tolist()==ref[3][key],f"selector {seed} {year} {key}")
    outcomes = measure(low_ids,high_ids,labels,masks)
    check(outcomes==ref[4],"scorer")
    packed = sum(masks[k].astype(np.uint8)*(1<<i) for i,k in enumerate(NAMES))
    data = np.column_stack((labels,low_ids,high_ids,packed)).astype(np.uint8).tobytes()
    return dict(seed=seed,year=year,n=len(labels),arms=outcomes),data


def total(rows):
    return {name:{k:sum(row["arms"][name][k] for row in rows)
                  for k in ("switched","correct","agreement","repairs","harm")}
            for name in ("rounded","original",*NAMES)}


def sensitivity(rows,a,b):
    years = sorted(set(r["year"] for r in rows))
    parts = []
    for year in years:
        group = [r for r in rows if r["year"]==year]
        n = sum(r["n"] for r in group)
        diff = sum(r["arms"][a]["correct"]-r["arms"][b]["correct"] for r in group)
        parts.append((diff,n))
    wins = sum(d>0 for d,_ in parts)
    draws = sum(d==0 for d,_ in parts)
    rng = random.Random(2718)
    sample = []
    for _ in range(4000):
        num,den = map(sum,zip(*rng.choices(parts,k=len(parts))))
        sample.append(100*num/den)
    sample.sort()
    num,den = map(sum,zip(*parts))
    delete = [100*(num-d)/(den-n) for d,n in parts]
    return dict(diff=num,points=100*num/den,wins=wins,ties=draws,losses=len(parts)-wins-draws,
                equal_speech_points=sum(100*d/n for d,n in parts)/len(parts),
                interval=[sample[99],sample[3899]],delete=[min(delete),max(delete)])


def run(folder,split,out):
    controls()
    out.mkdir()
    text = torch.cat([batch for _,batch,_ in speeches(folder,"train")])
    majority = int(text[:,12].bincount().argmax())
    rows = []
    fits = {}
    data = bytearray()
    dev = None if split=="dev" else json.loads((HERE/"dev.json").read_text())
    for s in SEEDS:
        net,record = train(text,s)
        fits[str(s)] = record
        if dev:
            check(record==dev["fits"][str(s)],"training drift")
        count = 0
        for year,cases,raw in speeches(folder,split):
            check(clean(raw)==cases[:,0].tolist()+cases[-1,1:].tolist(),"input")
            row,packet = score_case(net,cases,raw,s,year)
            data.extend(packet)
            rows.append(row)
            count += int((cases[:,12]==majority).sum())
        group = [r for r in rows if r["seed"]==s]
        values = total(group)
        n = sum(r["n"] for r in group)
        check(len(group)==(7 if split=="dev" else 23),"denominator")
        if not dev:
            full = values["original"]
            check(full["correct"]>max(.30*n,count) and full["harm"]>0 and full["repairs"]>0,"competence")
            check(values["oracle"]["correct"]-values["rounded"]["correct"]>=n/2000,"ceiling")
        print(s,n,"verified",flush=True)
    agg = total(rows)
    if not dev:
        a,b = [max(names,key=lambda k:agg[k]["correct"]) for names in (TRIAL,BASE)]
        check(agg[a]!=agg[b],"degenerate")
    else:
        a,b = dev["pair"]
    counts = sum(r["n"] for r in rows)
    contrast = sensitivity(rows,a,b)
    output = dict(training_positions=len(text),majority=majority,fits=fits,columns=NAMES,
                  n=counts,rows=rows,pooled=agg,pair=[a,b],contrast=contrast,
                  gate=contrast["diff"]*2000>=counts,
                  rows_digest=hashlib.sha256(data).hexdigest())
    with (out/"results.json").open("x") as f:
        json.dump(output,f,allow_nan=False,indent=2)
        f.write("\n")
    with (out/"cases.bin.gz").open("xb") as f:
        with gzip.GzipFile(filename="",mode="wb",mtime=0,fileobj=f) as gz:
            gz.write(data)


if __name__=="__main__":
    _,mode,folder,destination = sys.argv
    target = Path(destination)
    verify("development.sha256")
    check(mode in ("dev","evaluate","replicate"),"mode")
    if mode!="dev":
        verify("registration.sha256")
        if mode=="evaluate":
            check(target.resolve()==HERE/"evidence" and not target.exists(),"one evaluation")
        else:
            check((HERE/"evidence/cases.bin.gz").is_file(),"no completed original")
    run(Path(folder),"dev" if mode=="dev" else "test",target)
    if mode=="replicate":
        check((HERE/"evidence/results.json").read_bytes()==(target/"results.json").read_bytes(),
              "replication disagreement")
        print("Matched fits, selections, scores and uncompressed case records.")
