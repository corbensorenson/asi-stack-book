"""Read an exported run without importing the service or running either editor."""
from itertools import product
import json
from pathlib import Path
import sys


def demand(flag):
    if not flag:
        raise ValueError("Incomplete comparison or inconsistent outcome")


def audit(log):
    edits = log["edits"]
    demand([(r["target"],r["method"]) for r in edits] ==
           list(product(("dispatch","catalog"),("unchanged","transfer","diagnose","search"))))
    for e in edits:
        dispatch = e["target"]=="dispatch"
        labels = list("ABBA" if dispatch else "RXXR")
        hits = lambda values: sum(x==y for x,y in zip(values,labels,strict=True))
        trials = [["",e["initial"]],*e["attempts"]]
        demand(len(trials)<=4 and max(trials,key=lambda pair:hits(pair[1]))[0]==e["selected"])
        fresh = ["A","B",None,"B"] if dispatch else list("RXRR")
        old = ["A","B",None,None] if dispatch else ["R","X",None,None]
        yield (e["target"],e["method"],sum(x==y for x,y in zip(e["fresh"],fresh,strict=True)),
               sum(x!=y for x,y in zip(e["old"],old,strict=True)),8+4*len(trials)+len(trials)-1)
    waves = log["waves"]
    demand([(r["seed"],r["late"],r["method"],r["practice"]) for r in waves] ==
           [(s,l,m,p) for s,l in product(range(12),(False,True))
            for m,p in (("arrival",False),("lottery",False),("lottery",True))])
    for a in waves:
        rows = a["rows"]
        demand([(r["wave"],r["case"]) for r in rows]==list(product(range(2),range(6))))
        for j,r in enumerate(rows):
            visible = j<6 or not rows[j-6]["unmet"]
            fault = j in (1,4,5,8,11)
            demand(visible==r["visible"] and fault==r["fault"] and (visible or not r["checked"]))
            found = fault and r["checked"]
            timely = found and not (a["late"] and j%6>=4)
            demand((found,timely,not visible or fault and not timely)==(r["detected"],r["restored"],r["unmet"]))
        for group in (rows[:6],rows[6:]):
            demand(sum(r["checked"] for r in group)+a["practice"]<=4)
        yield ("queue",a["seed"],a["method"],a["practice"],a["late"],
               sum(r["unmet"] for r in rows),sum(not r["visible"] for r in rows))
    demand([(a["width"],a["memory"],a["checks"]) for a in log["scale"]] ==
           list(product((1,2,3),(False,True),(1,2))))
    for a in log["scale"]:
        paid = available = returned = 0
        english = [2,"Return orders within 45 days."]
        truth = [english,[2,"Retours sous 21 jours."],[1,"Returns by appointment."],None,english]
        for r,want in zip(a["rows"],truth,strict=True):
            pool = r["pool"]
            available += want in pool
            demand(len(pool)<=a["width"] and paid+len(pool)<=20)
            paid += len(pool)
            checks = []
            sent = None
            for pair in pool[:a["checks"]]:
                if paid>18:
                    break
                checks.append(pair[0])
                paid += 2
                if pair==want:
                    sent=pair
                    returned+=1
                    break
            demand(checks==r["checks"] and sent==r["sent"])
        yield ("scale",a["width"],a["memory"],a["checks"],available,returned,paid)


if __name__ == "__main__":
    for row in audit(json.loads(Path(sys.argv[1]).read_bytes())):
        print(*row)
