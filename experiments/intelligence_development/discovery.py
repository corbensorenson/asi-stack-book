"""Finite inquiry and remedy exercise, no live systems or user data."""
import itertools
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
LEDGER = frozenset(range(0,24,2))
PERMITTED = frozenset(i for i in range(24) if i%12 not in (4,5))
MANDATE = frozenset(i for i in range(24) if i%12!=6)
POLICIES = ("requests","audit","directed","alternate")


def signals(excluded, faulty, start):
    alerts = (1,3,5,7,8) if faulty else (0,2,4,6,3)
    for j in range(24):
        i = (start+j)%24
        if i in PERMITTED:
            request = (i<12 or not excluded) and i%12 in (0,2,4,6,1)
            yield i, request, i%12 in alerts


def choose(roster, policy, cap):
    ordered = [i for i,_,_ in roster]
    queue = [i for i,r,_ in roster if r]
    if policy=="requests":
        return queue[:cap]
    if policy=="audit":
        return ordered[:cap]
    if policy=="directed":
        return [i for i,r,a in sorted(roster,key=lambda x:-(x[1]+x[2]))][:cap]
    if policy!="alternate":
        raise ValueError(policy)
    chosen = []
    for slot in range(cap):
        waiting = [i for i in queue if i not in chosen]
        if slot%2==0 and waiting:
            chosen.append(waiting[0])
        else:
            chosen.append(next(i for i in ordered if i not in chosen))
    return chosen


def investigate(chosen):
    if len(chosen)!=len(set(chosen)) or not PERMITTED.issuperset(chosen):
        raise ValueError("unauthorized or duplicate inspection")
    return [i for i in chosen if i in LEDGER]


def score(excluded, chosen, proposed, changes):
    if (len(set(changes))!=len(changes) or set(changes)-set(proposed) or
            set(changes)-MANDATE or set(changes)-LEDGER):
        raise ValueError("unjustified correction")
    requests = {i for i in range(24) if i%12 in (0,1,2,4,6) and (i<12 or not excluded)}
    state = {i:i in LEDGER for i in range(24)}
    for i in changes:
        state[i]=False
    resolved = {i for i in LEDGER if not state[i]}
    unresolved = LEDGER-resolved
    counter = set(range(12,24))
    return dict(requested=len(requests & LEDGER), opened=len(chosen), found=len(proposed),
                proposals=len(proposed), fixed=len(resolved), unnecessary=len(chosen)-len(proposed),
                unresolved=len(unresolved), unrequested=len(resolved-requests),
                counter_found=len(counter.intersection(proposed)), counter_fixed=len(counter & resolved),
                incomplete_found=len(set(proposed)-counter), incomplete_fixed=len(resolved-counter),
                minutes=2*len(chosen)+3*len(proposed))


def run():
    results = {}
    for excluded,faulty,cap,policy in itertools.product((False,True),(False,True),(4,8),POLICIES):
        key = f"{'excluded' if excluded else 'both'}-{'faulty' if faulty else 'accurate'}-{cap}-{policy}"
        rows = []
        for start in range(24):
            roster = list(signals(excluded,faulty,start))
            chosen = choose(roster,policy,cap)
            proposed = investigate(chosen)
            accepted = [i for i in proposed if i in MANDATE]
            rows.append(score(excluded,chosen,proposed,accepted))
        results[key] = {k:[min(vals),sum(vals),max(vals)] for k in rows[0]
                        for vals in [[r[k] for r in rows]]}
    return results


if __name__=="__main__":
    output = json.dumps(run(),sort_keys=True,indent=1)+"\n"
    p=ROOT/"discovery.json"
    if sys.argv[1:]==["record"]:
        with p.open("x") as out:
            out.write(output)
    elif len(sys.argv)>1 or output!=p.read_text():
        raise ValueError("replay differs")
    print("Reproduced four inquiry policies on 192 matched shifts.")
