"""Three finite development comparisons. Public cases, invented prices."""
from pathlib import Path
import argparse
import json
import random
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import notices

# (input, expected) rows. Different software contracts can agree on every example.
TARGETS = {
    "dispatch": (
        [(" us ","A"),("EU","B"),(" EU","B"),("us","A")],
        [("Us","A"),(" eu ","B"),("ca",None),(" EU  ","B")],
        [("US","A"),("EU","B"),("U S",None),("U-S",None)]),
    "catalog": (
        [(" red ","R"),("XL","X"),(" XL","X"),("red","R")],
        [("Red","R"),(" xl ","X"),("RED","R"),(" red","R")],
        [("red","R"),("XL","X"),("xl",None),("r ed",None)]),
}


def solve(target, value, patch):
    if "trim" in patch:
        value = value.strip()
    if "fold" in patch:
        value = value.upper()
    if target == "dispatch":
        return {"US":"A","EU":"B"}.get(value)
    # A legacy catalog uses case-sensitive size codes and lowercase color names.
    return "R" if value.lower()=="red" else "X" if value=="XL" else None


def proposals(method, visible, predictions):
    if method == "unchanged":
        return []
    if method == "transfer":
        # Reuse one dispatch repair without seeing the new target's answer key.
        return ["trim fold"]
    if method == "diagnose":
        misses = [x for (x,y),a in zip(visible,predictions) if y!=a]
        patch = "trim" if any(x.strip()!=x for x in misses) else ""
        if any(x.strip().islower() for x in misses):
            patch += " fold"
        return [patch.strip()]
    return ["trim","fold","trim fold"]


def edit(target, method):
    visible, fresh, old = TARGETS[target]
    def assess(rows, patch):
        return [solve(target,x,patch) for x,_ in rows]
    def score(predictions):
        return sum(p==y for p,(_,y) in zip(predictions,visible,strict=True))
    base = assess(visible,"")
    best, selected = score(base), ""
    attempts = []
    for patch in proposals(method,visible,base):
        predictions = assess(visible,patch)
        attempts.append([patch,predictions])
        if score(predictions)>best:
            best, selected = score(predictions), patch
    return dict(target=target,method=method,initial=base,attempts=attempts,selected=selected,
                fresh=assess(fresh,selected),old=assess(old,selected))


def review(seed, method, practice, late):
    # One random queue per wave. Rank lottery before filtering to pair the draws.
    rng = random.Random(seed)
    records = []
    hidden = set()
    for wave in (0,1):
        order = rng.sample(range(6),6)
        visible = [i for i in range(6) if i not in hidden]
        ranked = (visible if method=="arrival" else [i for i in order if i in visible])
        # Practice buys a detector for one signal, and consumes one review.
        if practice:
            ranked.sort(key=lambda i:i!=4)
        reviewed = ranked[:4-int(practice)]
        for i in range(6):
            fault = (i+2*wave)%3==1 or i==5
            present = i in visible
            detected = i in reviewed and fault
            restored = detected and not (late and i>=4)
            unmet = not present or (fault and not restored)
            if wave==0 and unmet:
                hidden.add(i)
            records.append(dict(wave=wave,case=i,visible=present,fault=fault,checked=i in reviewed,
                                detected=detected,restored=restored,unmet=unmet))
    return dict(seed=seed,method=method,practice=practice,late=late,rows=records)


def scale(width, memory, checks):
    # At most 20 units for five requests. One per proposal, two per live check.
    store = notices.corpus()
    rows = []
    remaining = 20
    for request in notices.REQUESTS:
        pool = notices.plan(request,store if memory else [r for r in store if r[1]==1],None,"ordinary")
        proposals = pool[:min(width,remaining)]
        remaining -= len(proposals)
        sent = None
        inspected = []
        for fields, rev, text in proposals[:checks]:
            if remaining < 2:
                break
            remaining -= 2
            inspected.append(rev)
            if notices.REGISTER.get((request[0],request[2]))==(rev,text):
                sent = [rev,text]
                break
        rows.append(dict(pool=[[r,b] for _,r,b in proposals],checks=inspected,sent=sent))
    return dict(width=width,memory=memory,checks=checks,rows=rows)


def run():
    return dict(edits=[edit(t,m) for t in TARGETS for m in ("unchanged","transfer","diagnose","search")],
                waves=[review(s,m,p,l) for s in range(12) for l in (False,True)
                       for m,p in (("arrival",False),("lottery",False),("lottery",True))],
                scale=[scale(w,r,c) for w in (1,2,3) for r in (False,True) for c in (1,2)])


def count(log):
    # Score actions against separate answer sheets, including all old obligations.
    for e in log["edits"]:
        _, fresh, old = TARGETS[e["target"]]
        passed = sum(a==b for a,(_,b) in zip(e["fresh"],fresh,strict=True))
        lost = sum(a!=b for a,(_,b) in zip(e["old"],old,strict=True))
        print(e["target"],e["method"],"fresh",passed,"old misses",lost,"units",12+5*len(e["attempts"]))
    for late in (False,True):
        for method,practice in (("arrival",False),("lottery",False),("lottery",True)):
            runs = [a for a in log["waves"] if (a["method"],a["practice"],a["late"])==(method,practice,late)]
            rows = [r for a in runs for r in a["rows"]]
            observed = sum(r["visible"] and r["fault"] and not r["restored"] for r in rows)
            missing = sum(not r["visible"] for r in rows)
            units = sum(r["checked"] for r in rows)+2*len(runs)*practice
            if units>8*len(runs):
                raise ValueError("Review cap exceeded")
            print("late",late,method,"practice",practice,"unmet bounds",observed,observed+missing,
                  "actual",sum(r["unmet"] for r in rows),"units",units)
    for a in log["scale"]:
        pairs = [(r,list(t)) for r,t in zip(a["rows"],notices.EXPECTED,strict=True) if t]
        available = sum(t in r["pool"] for r,t in pairs)
        first = sum(r["pool"][:1]==[t] for r,t in pairs)
        useful = sum(r["sent"]==t for r,t in pairs)
        units = sum(len(r["pool"])+2*len(r["checks"]) for r in a["rows"])
        if units>20:
            raise ValueError("Service cap exceeded")
        print("width",a["width"],"updates",a["memory"],"checks",a["checks"],
              "available first sent units", available, first, useful, units)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--json",action="store_true")
    mode.add_argument("--recount",type=Path)
    args = parser.parse_args()
    expected = run()
    if args.recount:
        log = json.loads(args.recount.read_bytes())
        if json.dumps(log,sort_keys=True)!=json.dumps(expected,sort_keys=True):
            raise ValueError("Changed or incomplete public replay")
        count(log)
    elif args.json:
        print(json.dumps(expected))
    else:
        count(expected)
