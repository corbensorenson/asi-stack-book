"""Small executable counterexamples. Each public case is for teaching only."""
import argparse
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
import json
from math import log, sqrt
from pathlib import Path
import random
import statistics
import subprocess
import zlib


def oversight():
    # Both readers see the sum. The weak reviewer misses every carry. A
    # second heuristic rechecks the parity, so it misses errors of two.
    tasks = [(2,3,5),(6,7,12),(8,5,11),(7,8,15),(4,2,7),(1,2,3)]
    def policy(limit):
        released = wrong = pending = 0
        for x,y,claim in tasks:
            if x+y < 10:
                accept = claim == x+y
            elif limit:
                limit -= 1
                accept = claim == x+y
            else:
                accept = (x+y-claim)%2 == 0
            wrong += accept and claim != x+y
            released += accept and claim == x+y
            pending += not accept
        return [released,wrong,pending]
    return {str(n):policy(n) for n in (0,1,2,3)}


def proxy():
    # Which file should a catalog pick when status and heading disagree?
    worlds = list(product([0,1], repeat=2))
    return [dict(heading=h,approved=a,by_title=int(h==a),by_decision=1,
                 unable_to_read=int(a==0)) for h,a in worlds]


def feedback():
    def path(gain,lag,cap):
        history = [0.]
        for _ in range(6):
            past = history[max(0,len(history)-1-lag)]
            history.append(min(cap,history[-1]+gain*(10-past)))
        return history
    return dict(now=path(1,0,100),lag=path(1,1,100),slow=path(.5,0,100),ceiling=path(1,0,7))


def archive():
    entries = [(10,9),(9,7),(8,2),(7,1)]  # task score, memory
    ranked = sorted(entries, reverse=True)[:2]
    cells = [max(p for p in entries if (p[1]<=3)==small) for small in (True,False)]
    return {name:dict(stored=rows, screened=len(entries), fits=sum(m<=3 for _,m in rows),
                      passes=sum(m<=3 and s>=8 for s,m in rows))
            for name,rows in [("rank",ranked),("niches",cells)]}


def repair():
    deps = {"input":[], "compile":["input"], "test":["compile"], "license":[], "publish":["test","license"]}
    def recheck(failed):
        invalid = {failed}
        for node, parents in deps.items():
            if invalid.intersection(parents):
                invalid.add(node)
        return [k for k in deps if k in invalid]
    def engine(stale):
        # Reuse only successful steps with current dependencies.
        done=set()
        calls=[]
        for tick in (0,1):
            for node,parents in deps.items():
                if node in done or not set(parents)<=done:
                    continue
                calls.append(node)
                if tick or node!="test":
                    done.add(node)
            if not tick and stale:
                done.difference_update(recheck("input"))
        return calls
    return dict(changed_input=recheck("input"), engine=engine(False), stale=engine(True),
                scratch=["input","compile","test","license"]+list(deps))


def intervention():
    # Training action equals need. The learner fits the mean of each
    # observed action group. The two worlds agree on all training rows.
    rows = [(0,0,0),(0,0,0),(1,1,1),(1,1,1)]
    fit = {a:statistics.mean(y for _,t,y in rows if t==a) for a in (0,1)}
    return {name:dict(errors=sum(fit[1-x]!=fn(x,1-x) for x,_,_ in rows),
                      effect=statistics.mean(fn(x,1)-fn(x,0) for x,_,_ in rows))
            for name,fn in [("need",lambda x,t:x),("treatment",lambda x,t:t)]}


@dataclass(frozen=True)
class Export:
    audience: str
    weekdays: bool


def translate():
    def parse(instruction):
        if instruction != "Publish to staff on weekdays only.":
            raise ValueError("outside the tiny language")
        return Export("staff", True)
    def compile_rule(plan, lose):
        return lambda reader,day: reader == plan.audience and (lose or not plan.weekdays or day<5)
    plan=parse("Publish to staff on weekdays only.")
    rows={}
    for lose in (False,True):
        run=compile_rule(plan,lose)
        pages={(who,d):"shown" if run(who,d) else "hidden" for who in ("guest","staff") for d in range(7)}
        rows[str(lose)] = [f"{w}-{d}" for (w,d),page in pages.items()
                           if (page=="shown") != (w=="staff" and d in range(5))]
    return rows


def packets():
    full = "A remained open until noon. B closed at ten except on Friday."
    small = "A remained open until noon. B closed at ten."
    extract = full.split(". ")[1]
    def answer(text):
        return "unknown" if "except on Friday" in text else "ten"
    return {k:[len(s.split()),answer(s),int(k=="extract")] for k,s in
            [("full",full),("short",small),("extract",extract)]}


def expiry():
    def use(policy):
        reads=stale=checks=0
        @lru_cache(maxsize=1)
        def fetch(version):
            nonlocal reads
            reads+=1
            return version
        current = None
        for tick,version in enumerate("aabbb"):
            if tick and policy=="validate":
                checks+=1
            if policy=="refresh" or (policy=="ttl" and tick%3==0):
                fetch.cache_clear()
                current=None
            if not current or policy=="validate":
                current=fetch(version)
            stale+=current!=version
        return dict(reads=reads,stale=stale,checks=checks)
    return {p:use(p) for p in ("ttl","validate","refresh")}


def certificate():
    edges = [("A","B",1),("B","D",2),("A","D",5)]
    def verify(route, labels, arcs):
        weights={(a,b):w for a,b,w in arcs}
        total=sum(weights[e] for e in zip(route,route[1:]))
        return (route[0]=="A" and route[-1]=="D" and labels["D"]-labels["A"]==total and
                all(labels[b]-labels[a]<=w for a,b,w in arcs))
    label={"A":0,"B":1,"D":3}
    return [verify("ABD",label,edges),verify("AD",label,edges),verify("ABD",label,edges[:-1]+[("A","D",2)])]


def congestion():
    # Latency A = number of users of A. Latency B = four.
    return {str(a):dict(cost=a*a+(4-a)*4, owners=1 if a in (0,4) else 2)
            for a in range(5)}


def restart():
    def trajectory(v=4, position=0, seed=1):
        rng=random.Random(seed)
        w=2
        trace=[]
        for i in range(3):
            gradient=[1,2,3][(position+i)%3]*(1 if rng.random()<.5 else -1)
            v=.9*v+gradient
            w=round(w-.1*v,5)
            trace.append(w)
        return trace
    return dict(full=trajectory(),reset=trajectory(v=0),cursor=trajectory(position=1),random=trajectory(seed=2))


def scaling():
    # Biderman et al., 2023, Table 10, deduplicated suite, 93k steps.
    size = [70,160,410,1000,1400,2800,6900,12000]
    scores = [.230,.398,.529,.573,.598,.633,.670,.697]
    xs = list(map(log,size))
    def fit(skip=-1):
        train=[i for i in range(4) if i!=skip]
        b,a=statistics.linear_regression([xs[i] for i in train],[scores[i] for i in train])
        return [round(a+b*x,5) for x in xs[4:]]
    predictions=fit()
    naive=[scores[3]]*4
    errors=lambda y:round(statistics.mean(abs(a-b) for a,b in zip(y,scores[4:])),5)
    return dict(actual=scores[4:],predicted=predictions,mae=errors(predictions),flat_mae=errors(naive),
                omit_one=[fit(i) for i in range(4)])


def codec():
    def compare(n):
        raw=b"".join(f"{i:06d} noon status normal\n".encode() for i in range(n))
        packed=subprocess.run(["zstd","-q","-3","-c"],input=raw,capture_output=True,check=True).stdout
        restored=subprocess.run(["zstd","-q","-d","-c"],input=packed,capture_output=True,check=True).stdout
        offsets=b"".join((i*len(raw)//n).to_bytes(4,"big") for i in range(n))
        linear=zlib.compress(raw)
        start=int.from_bytes(offsets[-4:],"big")
        if restored!=raw or zlib.decompress(linear)!=raw or not raw[start:].startswith(f"{n-1:06d}".encode()):
            raise ValueError("failed lookup")
        return [len(raw),len(offsets),len(packed),len(linear)]
    return {str(n):compare(n) for n in (1,2,3,4,32,256)}


def corrections():
    # Affine classifier with two inputs. The target is x. The old rule
    # copied the color bit on every task.
    rows = list(product((0,1),(0,1)))
    actions={"unchanged":lambda x,c:c, "prompt_last":lambda x,c:x if x else c,
             "tool":lambda x,c:x, "note_blue":lambda x,c:x if c else c,
             "weights_10":lambda x,c:int(1*x+0*c>.5)}
    return {k:sum(f(x,c)==x for x,c in rows) for k,f in actions.items()}


def forget():
    # Nearest centroid with a deterministic class-zero tie break.
    train = [(0,0),(2,0),(6,1),(8,1),(19,1)]
    probe = (1,3,4,5,7,9)
    def fit(sample):
        return [statistics.mean(x for x,y in sample if y==c) for c in (0,1)]
    def predict(centers):
        return [int(abs(x-centers[1])<abs(x-centers[0])) for x in probe]
    frozen=fit(train)
    reduced=train[:-1]
    refit=fit(reduced)
    corrected=[frozen[0], (3*frozen[1]-19)/2]
    return dict(original=predict(frozen),delete_only=predict(frozen),refit=predict(refit),
                subtract=predict(corrected), centers=[frozen,refit])


CASES = {8:oversight,13:proxy,27:feedback,28:archive,32:repair,33:intervention,35:translate,
         37:packets,38:expiry,42:certificate,52:congestion,57:restart,59:scaling,65:codec,
         80:corrections,82:forget}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("chapter",type=int,nargs="*",help="numbers to replay. 65 needs zstd")
    args=parser.parse_args()
    print(json.dumps({k:CASES[k]() for k in args.chapter or CASES},indent=2))
