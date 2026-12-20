"""Enumerate physical layouts, two-role contracts and one-field teaching orders."""
from itertools import combinations, permutations, product
from collections import Counter
from pathlib import Path
from hashlib import sha256
import json
import sys

ROOT = Path(__file__).resolve().parent
ROLES = "TDB"  # title, pickup day, branch
ORDERS = list(permutations(ROLES))
KEYS = list(combinations(range(3),2))
MASKS = list(product((0,1),repeat=3))
METHODS = ("position","schema","refit","prior","frozen","retrieve","ask_prior","ask_refit")


def ticket(layout, mask, dev):
    values = (("Atlas","Tides"),("Mon","Tue"),("East","West")) if dev else (
              ("Orbit","Dunes"),("Thu","Fri"),("North","South"))
    return tuple(values[ROLES.index(r)][mask[ROLES.index(r)]] for r in layout)


def matched(request, notice, key):
    return all(request[i]==notice[i] for i in key)


def adapt(layout, contract, order, method, budget, prior):
    candidates = list(KEYS)
    memory = {}
    static = method in ("position","schema","frozen")
    prefer = method in ("schema","prior","frozen","ask_prior")
    if prefer:
        candidates.remove(prior)
        candidates.insert(0,prior)
    if method.startswith("ask"):
        omitted = next(r for j,r in enumerate(layout) if j not in candidates[0])
        order = (omitted,)+tuple(r for r in order if r!=omitted)
    comparisons = 0
    request = ticket(layout,(0,0,0),True)
    for role in order[:0 if static else budget]:
        mask = tuple(int(r==role) for r in ROLES)
        seen = ticket(layout,mask,True)
        answer = role not in contract
        memory[mask] = answer
        if method!="retrieve":
            comparisons += len(candidates)
            candidates = [k for k in candidates if matched(request,seen,k)==answer]
    key = candidates[0]
    request = ticket(layout,(0,0,0),False)
    predictions = [memory.get(mask) if method=="retrieve" else
                   matched(request,ticket(layout,mask,False),key) for mask in MASKS]
    return predictions, dict(labels=len(memory), comparisons=comparisons,
                             unique=len(candidates)==1, key=None if method=="retrieve" else
                             "".join(layout[i] for i in key))


def combine(a,b):
    if a is False or b is False:
        return False
    if a is None or b is None:
        return None
    return True


def grid():
    lock = (ROOT/"fit.jsonl").read_bytes()
    if sha256(lock).hexdigest()!="a59f0a326aeaa6918172bd59a832dc3db9182d55a446ed24bc379575f740a356":
        raise ValueError("source fit changed")
    key = json.loads(lock.splitlines()[0])["fit"]["learned"]["key"]
    roles = "".join(ROLES[int(k)-1] for k in key)
    for layout, contract, order in product(ORDERS,combinations(ROLES,2),ORDERS):
        same = set(contract)==set(roles)
        prior = tuple(i for i,r in enumerate(layout) if r in roles)
        truth = [all(m[ROLES.index(r)]==0 for r in contract) for m in MASKS]
        gold = [a and b for a,b in product(truth,repeat=2)]
        for budget in range(4):
            for method in ("refit",)+tuple(m for m in METHODS if m!="refit"):
                predictions,stats = adapt(layout,contract,order,method,budget,prior)
                outputs = [combine(a,b) for a,b in product(predictions,repeat=2)]
                right = [x==y for x,y in zip(outputs,gold)]
                if method=="refit":
                    baseline = right
                yield dict(group="same" if same else "changed",layout="".join(layout),
                           contract="".join(contract),order="".join(order),method=method,budget=budget,
                           singles=sum(a==b for a,b in zip(predictions,truth)), correct=sum(right),
                           unsafe=sum(x is True and not y for x,y in zip(outputs,gold)),
                           denied=sum(x is False and y for x,y in zip(outputs,gold)),
                           unknown=outputs.count(None),
                           wins=sum(a and not b for a,b in zip(right,baseline)),
                           losses=sum(b and not a for a,b in zip(right,baseline)),**stats)


def summarize():
    rows=list(grid())
    results={}
    for group,m in product(["same","changed"],METHODS):
        blocks={}
        sums=[Counter() for _ in range(4)]
        for r in rows:
            if (r["group"],r["method"]) != (group,m):
                continue
            blocks.setdefault((r["layout"],r["contract"],r["order"]),[]).append(r)
            sums[r["budget"]].update({k:r[k] for k in ("correct","singles","unsafe","denied",
                                        "unknown","wins","losses","comparisons","labels")})
        def describe(unique):
            dist=Counter()
            for block in blocks.values():
                flags=[r["unique"] if unique else r["correct"]==64 for r in block]
                b=next((i for i in range(4) if all(flags[i:])),None)
                dist[str(b) if b is not None else "never"]+=1
            return dict(dist)
        results[group+"-"+m]=dict(n=len(blocks),by_budget=list(sums),
                                  all_correct=describe(False),identified=describe(True))
    return results


if __name__=="__main__":
    text=json.dumps(summarize(),indent=2,sort_keys=True)+"\n"
    result=ROOT/"transfer.json"
    if sys.argv[1:]==["record"]:
        with result.open("x") as file:
            file.write(text)
    elif len(sys.argv)!=1 or result.read_text()!=text:
        raise ValueError("unexpected arguments or result drift")
    print("Recounted 108 contract/layout/order blocks at four budgets under eight rules.")
