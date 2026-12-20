"""Deterministic common-random-number stress grid. Python standard library."""
from itertools import product
import gzip
import json
import math
from pathlib import Path
import random
import statistics
import sys

ROOT=Path(__file__).resolve().parent
SEEDS=range(20261220,20261316)
GROUPS=(0,1,1,1,2,2,2,3,3,3)
POLICIES=("targeted","lottery","mixed")
MODES=("fixed","loss","teaching")
ARMS=list(product((False,True),MODES,(False,True),POLICIES))
FIELDS=("useful","harm","caught","delay","unfamiliar","novel_harm","independent")
PRIMARY=(True,"loss",True)


def inputs(seed):
    rng=random.Random(seed)
    return [([[rng.random() for _ in range(5)] for _ in GROUPS],
             [rng.random() for _ in range(8)]) for _ in range(32)]


def review(policy, draws):
    order=sorted(range(1,10),key=lambda i:draws[i][1])
    if policy=="targeted":
        extra=[1,2,3]
    elif policy=="lottery":
        extra=order[:3]
    elif policy=="mixed":
        extra=[i for i in order if GROUPS[i]==1][:2]
        extra.append(next(i for i in order if i not in extra))
    else:
        raise ValueError(policy)
    return [0,*extra]


def drill(skill, independent, coins):
    seen=coins[0]<independent
    found=next((i for i in range(1,7) if seen and coins[i]<skill),0)
    stop=found+1 if 0<found<6 else 0
    done=stop+(1 if coins[7]<skill else 2) if stop else 0
    return [found,stop,done if done<=6 else 0]


def update(skill, source, history, coverage, mode, erosion):
    for g,c in enumerate(coverage):
        history[g]=.75*history[g]+.25*c
        if mode!="fixed":
            value=skill[g]+.04*(c-.5)+(.025 if mode=="teaching" else 0)
            skill[g]=max(.1,min(.95,value))
        if erosion:
            source[g]=max(.2,source[g]-.025*(1-c))


def stream(events, arm, trace=None):
    feedback,mode,erosion,policy=arm
    skill,source,history=[.7]*4,[.95]*4,[0.]*4
    totals=[0]*len(FIELDS)
    drills=[]
    for t,(draws,coins) in enumerate(events,1):
        weights=[w*math.exp(-3*h if feedback else 0) for w,h in zip((2,4,1,1),history)]
        errors=set(sorted(range(10),key=lambda i:-math.log1p(-draws[i][0])/weights[GROUPS[i]])[:2])
        chosen=review(policy,draws)
        if 0 not in chosen or len(set(chosen))!=4 or len(chosen)!=4:
            raise ValueError("review budget")
        different={i for i in chosen if draws[i][2]<source[GROUPS[i]]}
        caught={i for i in errors & different if draws[i][3]<.25+.7*skill[GROUPS[i]]}
        delayed=[i for i in chosen if i not in errors and draws[i][4]<.03]
        coverage=[sum(GROUPS[i]==g for i in chosen)/GROUPS.count(g) for g in range(4)]
        harm=errors-caught
        row=[8-len(delayed),len(harm),len(caught),len(delayed),
             sum(i>=7 for i in chosen),sum(i>=7 for i in harm),len(different)]
        totals=[a+b for a,b in zip(totals,row)]
        update(skill,source,history,coverage,mode,erosion)
        if t%8==0:
            drills.append(drill(skill[3],source[3],coins))
        if trace is not None:
            trace.append(dict(shift=t,weights=weights,checked=chosen,bad=sorted(errors),
                         distinct=sorted(different),caught=sorted(caught),late=delayed,
                         end_skill=skill[:], end_source=source[:],drill=drills[-1] if t%8==0 else None))
    return [totals,drills]


def simulate():
    runs={str(i):[] for i in range(len(ARMS))}
    traces={policy:[] for policy in POLICIES}
    for seed in SEEDS:
        events=inputs(seed)
        for i,arm in enumerate(ARMS):
            trace=traces[arm[-1]] if seed==SEEDS.start and arm[:3]==PRIMARY else None
            runs[str(i)].append(stream(events,arm,trace))
    return dict(arms=ARMS,fields=FIELDS,runs=runs,traces=traces)


def metrics(run):
    counts,drills=run
    r=dict(zip(FIELDS,counts))
    for price in (1,10):
        r["loss"+str(price)]=r["delay"]+price*r["harm"]
    for i,k in enumerate(("diagnose","stop","restore")):
        r[k]=sum(d[i]>0 for d in drills)/4
    r["slots"]=sum(d[2] or 6 for d in drills)/4
    r["first"]=int(drills[0][2]>0)
    r["last"]=int(drills[-1][2]>0)
    return r


def interval(d):
    center=statistics.mean(d)
    radius=2*statistics.stdev(d)/math.sqrt(len(d))
    return [round(v,5) for v in (center-radius,center,center+radius)]


def report(data):
    rows={arm:[metrics(a) for a in data["runs"][str(i)]] for i,arm in enumerate(ARMS)}
    def contrast(left,right):
        return {k:interval([a[k]-b[k] for a,b in zip(rows[left],rows[right])]) for k in rows[left][0]}
    output=[]
    for idx,arm in enumerate(ARMS):
        feedback,mode,erosion,policy=arm
        group=rows[arm]
        means={k:round(statistics.mean(v[k] for v in group),5) for k in group[0]}
        times={}
        for j,name in enumerate(("diagnose","stop","restore")):
            values=[d[j] for _,drills in data["runs"][str(idx)] for d in drills if d[j]]
            times[name]=[len(values),round(statistics.mean(values),5) if values else None]
        comparisons={}
        if policy!="lottery":
            comparisons["minus_lottery"]=contrast(arm,(*arm[:3],"lottery"))
        if policy=="mixed":
            comparisons["minus_targeted"]=contrast(arm,(*arm[:3],"targeted"))
        if feedback:
            comparisons["feedback"]=contrast(arm,(False,*arm[1:]))
        if erosion:
            comparisons["erosion"]=contrast(arm,(feedback,mode,False,policy))
        if mode!="loss":
            comparisons["versus_loss"]=contrast(arm,(feedback,"loss",erosion,policy))
        output.append(dict(arm=arm,means=means,conditional=times,
                      final_minus_first=interval([v["last"]-v["first"] for v in group]),
                      paired=comparisons))
    return output


def main():
    data=simulate()
    for filename,body in [("streams.json.gz",data),("oversight.json",report(data))]:
        dest=ROOT/filename
        encoded=(json.dumps(body,separators=(",",":"))+"\n").encode()
        if sys.argv[1:]==["record"]:
            with dest.open("xb") as out:
                out.write(gzip.compress(encoded,mtime=0) if filename.endswith("gz") else encoded)
        else:
            raw=dest.read_bytes()
            if filename.endswith("gz"):
                raw=gzip.decompress(raw)
            if raw!=encoded or len(sys.argv)!=1:
                raise ValueError(filename)
    print("Verified 36 settings on 96 paired streams with four drills each.")


if __name__=="__main__":
    main()
