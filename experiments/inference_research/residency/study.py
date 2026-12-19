"""Run from the registered directory. Each new execution requires a new output folder."""
import csv
import gzip
import hashlib
import io
import json
import random
from pathlib import Path
import sys
from inputs import selected, check, raw
from model import CAPS, encode, ghost_depths, score, simulate
from independent import prefixes, reference, totals

HERE = Path(__file__).resolve().parent
N = {"conversation":7031,"toolagent":23608,"synthetic":3993,"dev":5000}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify(path):
    for row in path.read_text().splitlines():
        sha,name = row.split("  ")
        check(digest((HERE/name).read_bytes())==sha,"registration drift in "+name)


def audit_order(folder,name,rows):
    # Preflight never parses evaluation rows here.
    if name=="dev":
        return
    events = sorted(enumerate(map(json.loads,raw(folder,name)),1),
                    key=lambda r:(r[1]["timestamp"],r[0]))
    if name=="conversation":
        events = events[5000:]
    for (i,d),(j,t,path) in zip(events,rows,strict=True):
        blocks = [v for pos,v in enumerate(d["hash_ids"],1) if pos*512<d["input_length"]]
        check((i,d["timestamp"],blocks)==(j,t,list(path)),"split or boundary")


def contrast(a,b,lengths):
    delta = [4*(h-x)-(w-y) for (h,w,_),(x,y,_) in zip(a,b,strict=True)]
    diff = sum(delta)/(4*sum(lengths))
    out = {"net_points":round(100*diff,6),"wins":sum(v>0 for v in delta),
           "ties":delta.count(0),"losses":sum(v<0 for v in delta)}
    for size in (250,500,1000):
        windows = [(sum(delta[i:i+size]),4*sum(lengths[i:i+size]))
                   for i in range(0,len(delta),size)]
        rng = random.Random(1049)
        ratios = []
        for _ in range(2000):
            draw = rng.choices(windows,k=len(windows))
            num,den = map(sum,zip(*draw))
            check(den>0,"empty window draw")
            ratios.append(100*num/den)
        ratios.sort()
        leave = [100*(sum(delta)-x)/(4*sum(lengths)-n) for x,n in windows]
        out[str(size)] = {"windows":len(windows),
                          "central95":[round(ratios[i],6) for i in (49,1949)],
                          "deletion":[round(v,6) for v in (min(leave),max(leave))]}
    return out


def run(folder,cohorts,out):
    dev = json.loads((HERE/"dev.json").read_text())
    check(dev["arms"]==["none-0","lru-0","cap-2","step-2","ghost-1","grow-1"]
          and dev["comparator"]=="ghost-1","locked choices")
    out.mkdir()
    report = {}
    stream = io.StringIO()
    writer = csv.writer(stream,lineterminator="\n")
    writer.writerow(["sample","capacity","arrival","blocks","unlimited"]+
                    [f"{a}_{m}" for a in dev["arms"] for m in ("hits","writes","first_hits")])
    for name in cohorts:
        rows = list(selected(folder,name))
        check(len(rows)==N[name],"missing requests")
        audit_order(folder,name,rows)
        paths,upper = encode(rows)
        lens = list(map(len,paths))
        denom = sum(lens)
        check(denom>=10000,"inadequate resolution")
        other = list(prefixes(rows))
        check(upper==[v[0] for v in reference(other,denom,"lru",0)],"ceiling")
        for c in CAPS:
            past = list(ghost_depths(paths,c))
            prior = [v[0] for v in reference(other,c,"lru",0)]
            check(past==prior,"metadata")
            results,allrows = {},{}
            for label in dev["arms"]:
                rule,parameter = label.split("-")
                k = int(parameter)
                cases = list(simulate(paths,c,past,rule,k))
                second = list(reference(other,c,rule,k,prior))
                check(cases==second and len(cases)==len(rows),"replay")
                check(all(0<=u<=h<=m and 0<=w<=min(n,c)-h
                          for (h,w,u),m,n in zip(cases,upper,lens,strict=True)),"bounds")
                allrows[label] = cases
                core = score(cases,denom)
                check(core==totals(second,denom),"counts")
                if name in ("dev","synthetic"):
                    check(core==dev[name][str(c)]["arms"][label],"development drift")
                missed = sorted(n-r[0] for n,r in zip(lens,cases,strict=True))
                results[label] = dict(core,p95_missed=missed[(95*len(missed)-1)//100],
                    peak_occupancy=min(c,core["writes"]),
                    points_at_price={str(p):round(100*(core["hits"]-p*core["writes"])/denom,6)
                                     for p in (0,.05,.10,.25,.5,1)})
            for index,(n,m) in enumerate(zip(lens,upper,strict=True)):
                writer.writerow([name,c,index+1,n,m]+[v for a in dev["arms"] for v in allrows[a][index]])
            comparison = contrast(allrows["grow-1"],allrows["ghost-1"],lens)
            gain = 4*(results["grow-1"]["hits"]-results["ghost-1"]["hits"])
            gain -= results["grow-1"]["writes"]-results["ghost-1"]["writes"]
            check(comparison["net_points"]==round(100*(gain/(4*denom)),6),"contrast")
            report[f"{name}-{c}"] = dict(count=len(rows),upper=sum(upper),arms=results,
                                         contrast=comparison,gate=(100*gain>=4*denom))
    data = stream.getvalue().encode()
    with (out/"requests.csv.gz").open("xb") as f:
        with gzip.GzipFile(filename="",mode="wb",fileobj=f,mtime=0) as gz:
            gz.write(data)
    summary = dict(sha256_csv=digest(data),cells=report,
                   all_cells_pass=all(row["gate"] for row in report.values()))
    with (out/"results.json").open("x") as f:
        json.dump(summary,f,indent=2)
        f.write("\n")
    print("Verified",sum(x["count"] for x in report.values()),"arrivals across both capacities.")


if __name__=="__main__":
    _,mode,cache,destination = sys.argv
    check(mode in ("preflight","evaluate","replicate"),"mode")
    verify(HERE/"development.sha256")
    if mode!="preflight":
        verify(HERE/"registration.sha256")
        if mode=="evaluate":
            check(not (HERE/"evidence").exists() and Path(destination).resolve()==HERE/"evidence","one evaluation")
        else:
            check((HERE/"evidence/results.json").is_file(),"incomplete first run")
    run(Path(cache),["synthetic","dev"] if mode=="preflight" else ["conversation","toolagent"],
        Path(destination))
    if mode=="replicate":
        check((HERE/"evidence/results.json").read_bytes()==(Path(destination)/"results.json").read_bytes(),
              "replication disagreement")
        print("All scores and uncompressed case bytes match.")
