"""Offline recount of every saved contribution. No simulator import or network."""
from pathlib import Path
import csv
import gzip
import hashlib
import io
import json
from collections import Counter

ROOT = Path(__file__).resolve().parent


def require(condition):
    if not condition:
        raise ValueError("Record disagreement")


def audit():
    for manifest in ("registration.sha256","outcome.sha256"):
        for row in (ROOT/manifest).read_text().splitlines():
            expected,name = row.split("  ")
            require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected)
    summary = json.loads((ROOT/"evidence/results.json").read_bytes())
    cases = gzip.decompress((ROOT/"evidence/requests.csv.gz").read_bytes())
    require(hashlib.sha256(cases).hexdigest()==summary["sha256_csv"])
    rows = csv.reader(io.StringIO(cases.decode()))
    arms = ["none-0","lru-0","cap-2","step-2","ghost-1","grow-1"]
    require(next(rows)==["sample","capacity","arrival","blocks","unlimited"]+
            [f"{arm}_{name}" for arm in arms for name in ("hits","writes","first_hits")])
    passed = []
    for name,n in (("conversation",7031),("toolagent",23608)):
        for cap in (512,4096):
            cell = summary["cells"][f"{name}-{cap}"]
            misses = [[] for _ in arms]
            hits,writes,used = [[0]*6 for _ in range(3)]
            value = Counter()
            blocks = limit = 0
            for i in range(n):
                stream,c,j,b,ceiling,*measures = next(rows)
                require((stream,int(c),int(j))==(name,cap,i+1))
                require(0<=int(ceiling)<=int(b) and len(measures)==18)
                blocks += int(b)
                limit += int(ceiling)
                net = []
                for a in range(6):
                    h,w,u = map(int,measures[3*a:3*a+3])
                    require(0<=u<=h<=int(ceiling) and 0<=w<=min(cap,int(b))-h)
                    used[a] += u
                    require(used[a]<=writes[a])
                    hits[a] += h
                    writes[a] += w
                    misses[a].append(int(b)-h)
                    net.append(h-w/4)
                value["wins" if net[-1]>net[-2] else "ties" if net[-1]==net[-2] else "losses"]+=1
            require(n==cell["count"] and limit==cell["upper"] and blocks>=10000)
            for j,arm in enumerate(arms):
                a = cell["arms"][arm]
                require((hits[j],writes[j],writes[j]-used[j],blocks)==
                        (a["hits"],a["writes"],a["unused"],a["eligible"]))
                require(sorted(misses[j])[(n*95+99)//100-1]==a["p95_missed"])
                require(a["peak_occupancy"]==min(cap,writes[j]))
                for price,points in a["points_at_price"].items():
                    require(abs(points-100*(hits[j]-float(price)*writes[j])/blocks)<.00000051)
            diff = 100*(hits[5]-hits[4]+(writes[4]-writes[5])/4)/blocks
            require(abs(cell["contrast"]["net_points"]-diff)<.00000051)
            require(all(value[k]==cell["contrast"][k] for k in ("wins","ties","losses")))
            require(cell["gate"]==(diff>=1))
            passed.append(cell["gate"])
            print(name,cap,n,"requests",round(diff,4),"points")
    require(next(rows,None) is None and summary["all_cells_pass"]==all(passed))
    print("Passed cells",sum(passed),"of",len(passed))


if __name__=="__main__":
    audit()
