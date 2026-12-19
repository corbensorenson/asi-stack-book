"""Validate call provenance and reconstruct paired contrasts. Python 3.11+."""
from collections import Counter
from functools import lru_cache
import argparse
from study import *
from reuse import decide
from run import file_hashes

RAW = ROOT/"raw"
LOCAL = list(range(10))
TRANSFER = list(range(10,14))
COSTS = ("inputs","outputs","ns","build_ns","src")
TOTALS = (*COSTS,"tokens","correct","unsupported","lost","scope_lost","missing",
          "missing_scope","invalid","wrong_known","unknown_guesses","abstain","expanded","rescued","remaining")


def read(raw, model, split, inputs=None):
    path = raw/f"{model}-{split}.jsonl"
    meta,*rows,tail = map(json.loads,path.read_text().splitlines())
    seal = (ROOT/"freeze.json").read_bytes()
    frozen = json.loads(seal)
    assert __debug__ and frozen["files"]==file_hashes()
    assert frozen["frozen"]<=meta["started"]<tail["finished"]
    assert meta["freeze"]==digest(seal) and meta["model"]==model and meta["split"]==split
    assert meta["snapshot"]==MODELS[model][1]
    assert [(r["i"],r["n"],r["arm"]) for r in rows]==schedule(model,split)
    out = {}
    for row in rows:
        i,n,arm = key = (row["i"],row["n"],row["arm"])
        assert key not in out and row["ns"]>row["build_ns"]>0 and row["peak"]>0
        assert row["inputs"]>0 and 0<row["outputs"]<=(152 if arm=="write" else 6 if arm.startswith("one") else 64)
        assert row["stop"] in ("length","stop")
        if i<10 or inputs:
            from run import writer
            note = writer(raw,arm[3:],i) if arm.startswith("via") else None
            prompt,source = brief(i,n,arm,inputs,note)
            assert digest(prompt.encode())==row["prompt"] and list(source)==row["fields"]
        out[key] = row
    return meta,out


def load(raw,inputs=None):
    runs, info = {}, {}
    for model in MODELS:
        dev, examples = read(raw,model,"dev")
        meta, runs[model] = read(raw,model,"test",inputs)
        assert meta["files"]==dev["files"]
        info[model] = dict(load_warm_ns=meta["load_warm_ns"],dev=[parse(x["text"]) for x in examples.values()],
                           calls=len(runs[model]),peak=max(x["peak"] for x in runs[model].values()))
    meta, repeat = read(raw,"e2","repeat",inputs)
    assert meta["files"]==read(raw,"e2","test",inputs)[0]["files"]
    check = {}
    for key,b in repeat.items():
        a = runs["e2"][key]
        assert a["prompt"]==b["prompt"] and a["rendered"]==b["rendered"]
        check[key[2]] = dict(same_text=a["text"]==b["text"],same_decisions=parse(a["text"])==parse(b["text"]),
                             ns=[a["ns"],b["ns"]])
    return runs,info,check,json.loads((raw/"overhead.json").read_text())


def gold(i):
    if i<10:
        return BRIEFS[i][1]
    return [(v,"","external","") for _,v in EXTERNAL["rows"][10*(i-10):10*(i-9)]]


def cell(runs, bench, model, i, arm, n=None):
    if n is None:
        n = SIZES[i+1] if i<10 else 0
    rows = runs[model]
    full = rows[i,n,"full"]
    original = parse(full["text"])
    extra = Counter()
    expanded = 0
    first = None
    key = arm
    if arm in ("preflight","retry"):
        short = rows[i,n,"short"]
        first = parse(short["text"])
        expanded = int(decide(arm,i,first,short["fields"]))
        key = ("links" if arm=="preflight" else "full") if expanded else "short"
        if expanded and arm=="retry":
            extra.update({k:short[k] for k in COSTS})
        elif expanded:
            extra.update(ns=short["build_ns"],build_ns=short["build_ns"])
        extra.update(ns=bench["checks"][model][str(i)+arm])
    elif arm.startswith("via"):
        w = runs[arm[3:]][i,n,"write"]
        extra.update({k:w[k] for k in COSTS})
    row = rows[i,n,key]
    pred = parse(row["text"])
    res = {k:row[k]+extra[k] for k in COSTS}
    res.update(tokens=res["inputs"]+res["outputs"], expanded=expanded, model=model, arm=arm,
               i=i,n=n,answer=pred,action=key,invalid=pred.startswith("!")*10,
               gold="".join(r[0] for r in gold(i)),peak=row["peak"],types={},lost_which=[])
    for k in TOTALS:
        res.setdefault(k,0)
    for j,(truth,refs,kind,_) in enumerate(gold(i)):
        hit = truth==pred[j]
        wrong = not hit and pred[j] in "YN"
        drop = original[j]==truth and not hit
        missing = i<10 and not key.startswith("via") and not set(refs.split("+"))<=set(row["fields"])
        res["correct"] += hit
        res["lost"] += drop
        res["unsupported"] += wrong
        res["wrong_known"] += wrong and truth!="?"
        res["unknown_guesses"] += wrong and truth=="?"
        res["abstain"] += pred[j]=="?"
        res["scope_lost"] += drop and kind=="scope"
        res["missing"] += missing
        res["missing_scope"] += missing and kind=="scope"
        if drop:
            res["lost_which"].append(j+1)
        if first is not None and first[j]!=truth:
            res["rescued"] += hit
            res["remaining"] += not hit
        pair = res["types"].setdefault(kind,[0,0])
        pair[0] += hit
        pair[1] += 1
    return res


def total(rows):
    t = {k:sum(r[k] for r in rows) for k in TOTALS}
    t["count"] = 10*len(rows)
    t["by_type"] = {kind:[sum(r["types"].get(kind,[0,0])[j] for r in rows) for j in range(2)]
                    for kind in sorted({k for r in rows for k in r["types"]})}
    if rows[0]["arm"].startswith("via") or rows[0]["i"]>=10:
        t["missing"] = t["missing_scope"] = None
    return t


@lru_cache(None)
def draws(n):
    rng = random.Random(8173)
    return [rng.choices(range(n),k=n) for _ in range(10000)]


def contrast(base,rows):
    assert [r["i"] for r in rows]==[r["i"] for r in base]
    n = len(rows)
    out = total(rows)
    both = [(a,b) for a,b in zip(base,rows) if not (a["invalid"] or b["invalid"])]
    out["paired_valid"] = [sum(a["correct"] for a,b in both),sum(b["correct"] for a,b in both),10*len(both)]
    ref = total(base)
    stats = []
    for k in ("tokens","ns","correct","unsupported"):
        a = [r[k] for r in base]
        b = [r[k] for r in rows]
        if k in ("tokens","ns"):
            vals = sorted(100*(1-sum(b[j] for j in d)/sum(a[j] for j in d)) for d in draws(n))
            point = 100*(1-out[k]/ref[k])
        else:
            scale = 10/n if k=="correct" else 1
            vals = sorted(sum(b[j]-a[j] for j in d)*scale for d in draws(n))
            point = (out[k]-ref[k])*scale
        stats.append([round(v,4) for v in (vals[249],point,vals[9749])])
    out.update(token_saving=stats[0],time_saving=stats[1],accuracy_pp=stats[2],extra_unsupported=stats[3])
    out["passes"] = bool(stats[0][0]>=30 and stats[1][0]>=20 and stats[2][0]>=-2 and
                         stats[3][2]<=0 and not out["scope_lost"] and out["missing_scope"]==0)
    return out


def summarize(raw=RAW,inputs=None):
    runs,info,repeat,bench = load(raw,inputs)
    result = dict(info=info, repeat=repeat, baseline={}, transfer={}, grid={}, long={}, cooperation={}, reuse={})
    ledger = []
    def group(model,ids,arms):
        base = [cell(runs,bench,model,i,"full") for i in ids]
        table = {"full":total(base)}
        for a in arms:
            rows = [cell(runs,bench,model,i,a) for i in ids]
            table[a] = contrast(base,rows)
        return table
    for m in MODELS:
        result["baseline"][m] = group(m,LOCAL,["links","short","bare","retry","preflight"])
        result["transfer"][m] = group(m,TRANSFER,["extract","bare"])
        if m in ("e2","q4"):
            result["grid"][m] = group(m,LOCAL,[f"{k}-{r}" for k in GRID for r in RATIOS] if m=="e2" else ["extract-4"])
        for i,n,arm in runs[m]:
            if arm!="write" and not arm.startswith("one"):
                ledger.append(cell(runs,bench,m,i,arm,n))
        for i in LOCAL:
            for policy in ("retry","preflight"):
                ledger.append(cell(runs,bench,m,i,policy))
    result["cooperation"] = group("g12",WRITES,["links"]+["via"+m for m in MODELS])
    for m in MODELS:
        notes = [runs[m][i,SIZES[i+1],"write"] for i in WRITES]
        result["cooperation"]["via"+m]["writer"] = {k:sum(x[k] for x in notes) for k in COSTS}
    for n in (512,1024,2048,4096,8192,16384):
        result["long"][str(n)] = {k:total([cell(runs,bench,"e2",i,k,n) for i in (0,3)]) for k in ("full","extract-4")}
    single = [(r,parse(r["text"],1),gold(i)[int(a[3:])][0]) for (i,n,a),r in runs["e2"].items() if a.startswith("one")]
    assert len(single)==100
    for n,over in bench["ns"].items():
        seq = single[:int(n)]
        gen = sum(r["ns"]-r["build_ns"] for r,_,_ in seq)
        result["reuse"][n] = dict(correct=sum(x==y for _,x,y in seq),tokens=sum(r["inputs"]+r["outputs"] for r,_,_ in seq),
            measured_ns=sum(r["ns"] for r,_,_ in seq), generation_ns=gen,
            unchecked_ns=gen+over["build"]+over["read"], checked_ns=gen+over["build"]+over["read"]+over["check"],
            direct_ns=gen+over["direct"],**over)
    result["revisions"] = dict(historical=group("e2",[0,3],["links","old"]),missing_limits=group("e2",LOCAL,["links","short"]))
    result["updates"] = bench["updates"]
    return result,ledger


if __name__=="__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--raw",type=Path,default=RAW)
    p.add_argument("--external",type=Path)
    a = p.parse_args()
    ext = None
    if a.external:
        data = a.external.read_bytes()
        assert digest(data)==EXTERNAL["sha256"]
        ext = json.loads(data)
    report,ledger = summarize(a.raw,ext)
    if a.raw==RAW and (ROOT/"summary.json").exists():
        assert report==json.loads((ROOT/"summary.json").read_text())
    print(len(ledger),"comparisons reconstructed, including policy replays")
    for m,t in report["baseline"].items():
        print(m,{k:v["correct"] for k,v in t.items()})
