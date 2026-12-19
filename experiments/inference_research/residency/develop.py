"""One development grid, plus independent synthetic and adversarial checks."""
from pathlib import Path
import hashlib
import json
import sys
from inputs import selected, check
from model import CAPS, GRID, RULES, encode, ghost_depths, score, simulate
from independent import prefixes, reference, totals


def replay(rows,c,settings):
    paths,ceiling = encode(rows)
    requests = list(prefixes(rows))
    denom = sum(map(len,requests))
    maxhits = [r[0] for r in reference(requests,denom,"lru",0)]
    check(maxhits==ceiling,"ceiling")
    ghost = list(ghost_depths(paths,c))
    ghost2 = [r[0] for r in reference(requests,c,"lru",0)]
    check(ghost==ghost2,"history")
    result = {}
    for rule,k in settings:
        records = list(simulate(paths,c,ghost,rule,k))
        other = list(reference(requests,c,rule,k,ghost2))
        check(records==other,"replay")
        check(all(h<=best and u<=h and h+w<=min(len(p),c)
                  for (h,w,u),best,p in zip(records,ceiling,paths,strict=True)),"range")
        counts = score(records,denom)
        check(counts==totals(other,denom),"accounting")
        result[f"{rule}-{k}"] = counts
    return result, sum(ceiling)


def controls():
    empty = [(0,0,0)]*100
    injected = empty[:-1]+[(1,0,0)]
    for measure in (score,totals):
        check(measure(empty,100)["net"]==0 and measure(injected,100)["net"]==.01,"sensitivity")
        check(measure([(0,4,0)],100)["net"]==-.01,"reversal")
    examples = {"cold_suffix":[(1,2,i,i+1,i+2,i+3) for i in range(3,43,4)],
                "repeat":[tuple(range(10))]*2,
                "fork":[(),(1,2),(1,3),(2,3),(1,3),(4,),(1,3),tuple(range(50)),(1,3)]}
    output = {}
    for name,paths in examples.items():
        rows = [(i,i,p) for i,p in enumerate(paths)]
        result,best = replay(rows,12,[("none",0),("lru",0)]+[(rule,1) for rule in RULES])
        output[name] = result
        a = result["grow-1"]
        b = result["lru-0"]
        if name=="cold_suffix":
            check(a["net"]>b["net"] and best==18 and a["hits"]==17,"favorable")
        if name=="repeat":
            check(a["hits"]==1 and b["hits"]==10 and a["net"]<b["net"],"repeat loss")
        if name=="fork":
            check(best==7 and b["hits"]==5,"branch identification")
    return output


def run(folder):
    result = {"controls":controls()}
    for segment in ("synthetic","dev"):
        rows = list(selected(folder,segment))
        report = {}
        for c in CAPS:
            settings = [("none",0),("lru",0)]+[(r,k) for r in RULES for k in GRID]
            arms,upper = replay(rows,c,settings)
            report[str(c)] = dict(arms=arms,unlimited=upper)
            check(0<arms["lru-0"]["hits"]<=upper,"activation")
            check(arms["grow-1"]["writes"]<arms["lru-0"]["writes"],"selectivity")
            print(segment,c,len(arms),"paired checks",flush=True)
        result[segment] = report
    def key(arm):
        a = [t["arms"][arm] for t in result["dev"].values()]
        return sum(4*x["hits"]-x["writes"] for x in a),-sum(x["writes"] for x in a),-int(arm.split("-")[1])
    selected_arms = [max([f"{r}-{k}" for k in GRID],key=key) for r in RULES]
    controls_only = ["none-0","lru-0", *selected_arms[:-1]]
    result["arms"] = controls_only+[selected_arms[-1]]
    result["comparator"] = max(controls_only,key=key)
    print(result["arms"], result["comparator"])
    return result


if __name__=="__main__":
    data = run(Path(sys.argv[1]))
    with Path(sys.argv[2]).open("x") as f:
        json.dump(data,f,indent=2)
        f.write("\n")
