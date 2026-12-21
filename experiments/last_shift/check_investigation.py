"""Read an exported run without importing the service or running either editor."""
from itertools import product
import json
import random
from pathlib import Path
import sys


def demand(flag):
    if not flag:
        raise ValueError("Incomplete comparison or inconsistent outcome")


def same(actual, expected):
    # Numeric equality alone treats a boolean as an integer.
    demand(json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True))


def check_edit(e):
    # Reconstruct outputs from input spellings, independently of the runner.
    if e["target"]=="dispatch":
        inputs = [" us ","EU"," EU","us","Us"," eu ","ca"," EU  ","US","EU","U S","U-S"]
        accepted = {"US":"A","EU":"B"}
    else:
        inputs = [" red ","XL"," XL","red","Red"," xl ","RED"," red","red","XL","xl","r ed"]
        accepted = {"red":"R","RED":"R","Red":"R","XL":"X"}
    def outputs(patch):
        tokens = inputs
        if patch in ("trim","trim fold"):
            tokens = [t.strip() for t in tokens]
        if patch in ("fold","trim fold"):
            tokens = [t.upper() for t in tokens]
        return [accepted.get(t) for t in tokens]
    # In both visible sets a failed padded lowercase example triggers both fixes.
    plans = {"unchanged":[], "transfer":["trim fold"], "diagnose":["trim fold"],
             "search":["trim","fold","trim fold"]}
    same(e["initial"], outputs("")[:4])
    same(e["attempts"], [[patch,outputs(patch)[:4]] for patch in plans[e["method"]]])
    final = outputs(e["selected"])
    same(e["fresh"],final[4:8])
    same(e["old"],final[8:])


def check_assignment(a, rows):
    draw = random.Random(a["seed"])
    for group in (rows[:6], rows[6:]):
        order = draw.sample(range(6),6)
        def rank(i):
            return (a["practice"] and i!=4, i if a["method"]=="arrival" else order.index(i))
        slots = 4-int(a["practice"])
        eligible = [i for i,r in enumerate(group) if r["visible"]]
        reviewed = sorted(eligible,key=rank)[:slots]
        same([r["checked"] for r in group],[i in reviewed for i in range(6)])


def audit(log):
    demand(set(log)=={"edits","waves","scale"})
    edits = log["edits"]
    demand([(r["target"],r["method"]) for r in edits] ==
           list(product(("dispatch","catalog"),("unchanged","transfer","diagnose","search"))))
    for e in edits:
        check_edit(e)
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
        check_assignment(a,rows)
        for j,r in enumerate(rows):
            demand(all(type(r[k])==bool for k in ("visible","fault","detected","restored","unmet")))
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
        pine = [[3,"Unlimited returns."],english,[1,"Return orders within 30 days."]]
        french = [truth[1],[1,"Retours sous 14 jours."]]
        cedar = [[2,"No returns accepted."],truth[2]]
        menus = [pine,french,cedar,[],pine]
        for r,want,menu in zip(a["rows"],truth,menus,strict=True):
            permitted = menu if a["memory"] else menu[-1:]
            same(r["pool"],permitted[:min(a["width"],20-paid)])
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
            same([r["checks"],r["sent"]],[checks,sent])
        yield ("scale",a["width"],a["memory"],a["checks"],available,returned,paid)


if __name__ == "__main__":
    # Emit nothing until even the final cohort has passed.
    verified = list(audit(json.loads(Path(sys.argv[1]).read_bytes())))
    for row in verified:
        print(*row)
