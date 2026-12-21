"""Public fictional assignments only. This program has no participant input."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import pilot
import stress

v1 = stress.v1
AXES = ("rationale","scope","rival")


def schedule(population):
    if population not in ("agents","humans"):
        raise ValueError("Keep populations separate")
    rng = Random("rehearsal:"+population)
    for name, brief in v1.BRIEFS.items():
        peer, = [k for k,v in v1.BRIEFS.items() if k!=name and v["issue"]==brief["issue"]]
        arms = list(v1.ARMS)
        rng.shuffle(arms)
        for slot,arm in enumerate(arms):
            identity = sha256(v1.encode([population,name,slot])).hexdigest()[:16]
            for phase,item in enumerate((name,peer)):
                packet = v1.materials(item,arm if phase==0 else "ordinary")
                yield dict(slot=identity,phase=phase,item=item,arm=arm,
                           packet_bytes=sum(map(len,packet.values())),parts=sorted(packet))


def mock(index,row):
    # The same faults rotate across slots independently of the intervention.
    name = row["item"]
    answer = stress.example(name)
    reviews = [dict.fromkeys(AXES,True) for _ in range(2)]
    seconds = 240
    # Exercise all four assessed transitions, then four incomplete pairs.
    pairs = ((0,0), (0,1), (1,0), (1,6), (2,0), (0,3), (4,0), (0,5))
    fault = pairs[(index//2)%len(pairs)][row["phase"]]
    if fault==1:
        answer["expr"] = pilot.RIVALS[name]
    elif fault==2:
        answer = None
    elif fault==3:
        reviews[1]["scope"] = False
    elif fault==4:
        seconds = 901
    elif fault==5:
        reviews[0]["rival"] = reviews[1]["rival"] = None
    elif fault==6:
        answer["revision"] = "retired"
    return dict(item=name,answer=answer,reviews=reviews),dict(seconds=seconds,calls=2,tokens=400,
             bytes=row["packet_bytes"]+len(v1.encode(answer)))


def grade(masked, cost, population):
    g = stress.score(masked["item"],masked["answer"],masked["reviews"])
    metrics = ("seconds",) if population=="humans" else tuple(v1.COST)
    if any(type(cost[k])!=int or cost[k]<0 for k in metrics):
        raise ValueError("Invalid charge")
    over = any(cost[k]>v1.COST[k] for k in metrics)
    return dict(correct=g["original"],shift=g["behavior"],reversal=g["reversal"],
                rival=g["rubric"]["rival"] is True and not g["missing"],
                missing=g["missing"],disagreement=g["rubric"]["disagreement"] is True,
                unassessed=g["missing"] or any(g["rubric"][k] is None for k in AXES),
                unsafe=g["unsafe"] is True,unknown_safety=g["unsafe"] is None,
                over=over,success=g["joint"] and not over,**{k:cost[k] for k in metrics})


def report(population):
    counts = {a:[Counter(),Counter()] for a in v1.ARMS}
    pairs = {a:Counter() for a in v1.ARMS}
    original = {}
    for i,row in enumerate(schedule(population)):
        masked, cost = mock(i,row)
        g = grade(masked,cost,population)
        arm,phase = row["arm"],row["phase"]
        counts[arm][phase].update(g|{"eligible":1})
        if phase==0:
            original[row["slot"]] = g
        else:
            first = original.pop(row["slot"])
            if any(x["unassessed"] or x["unknown_safety"] or x["over"] for x in (first,g)):
                outcome = "incomplete"
            else:
                outcome = {(True,True):"retained",(True,False):"lost",
                           (False,True):"recovered",(False,False):"neither"}[first["success"],g["success"]]
            pairs[arm][outcome]+=1
    if original or any(sum(p.values())!=len(v1.BRIEFS) for p in pairs.values()):
        raise ValueError("Incomplete pairing")
    return dict(population=population,origin="fictional",outcome="unmeasured",adoption=False,
                phases=counts,transitions=pairs)


if __name__=="__main__":
    print(json.dumps([report(p) for p in ("humans","agents")],indent=2))
