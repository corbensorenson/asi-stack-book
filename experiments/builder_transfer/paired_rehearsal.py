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


def checked_schedule(population):
    """Check the whole allocation before scoring. A completed pair still owns its slot."""
    seen_slots = set()
    expected = {(name,arm) for name in v1.BRIEFS for arm in v1.ARMS}
    pending = {}
    rows = list(schedule(population))
    for row in rows:
        phase, slot, item, arm = (row[k] for k in ("phase","slot","item","arm"))
        if (type(phase)!=int or phase not in (0,1) or not slot
                or item not in v1.BRIEFS or arm not in v1.ARMS):
            raise ValueError("Invalid allocation")
        packet = v1.materials(item,arm if phase==0 else "ordinary")
        if row["parts"]!=sorted(packet) or row["packet_bytes"]!=sum(map(len,packet.values())):
            raise ValueError("Changed material or charge")
        if phase==0:
            if slot in seen_slots or (item,arm) not in expected:
                raise ValueError("Repeated assignment")
            seen_slots.add(slot)
            expected.remove((item,arm))
            pending[slot] = (item,arm)
        else:
            if slot not in pending:
                raise ValueError("Unassigned follow-up")
            previous, condition = pending.pop(slot)
            if (condition!=arm or item==previous or
                    v1.BRIEFS[previous]["issue"]!=v1.BRIEFS[item]["issue"]):
                raise ValueError("Changed assignment")
    if pending or expected:
        raise ValueError("Incomplete pairing")
    return rows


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


def evaluate_assignment(row, packet, masked, cost, population):
    """Check delivery outside the masked review. Extra transport bytes count as overhead."""
    arm = row["arm"] if row["phase"] == 0 else "ordinary"
    if (masked["item"] != row["item"] or packet != v1.materials(row["item"], arm)
            or row["parts"] != sorted(packet) or row["packet_bytes"] != sum(map(len,packet.values()))):
        raise ValueError("Assignment mismatch")
    return grade(masked, cost, population, row["packet_bytes"])


def grade(masked, cost, population, assigned_bytes=None):
    if population not in ("agents","humans") or set(masked)!={"item","answer","reviews"}:
        raise ValueError("Require a masked packet and one known population")
    metrics = ("seconds",) if population=="humans" else tuple(v1.COST)
    if any(type(cost.get(k))!=int or cost[k]<0 for k in metrics):
        raise ValueError("Invalid charge")
    if population=="agents":
        # Without the assignment only a lower bound shared by every arm is available.
        if assigned_bytes is None:
            assigned_bytes = min(sum(map(len,v1.materials(masked["item"],a).values())) for a in v1.ARMS)
        if cost["bytes"] < assigned_bytes + len(v1.encode(masked["answer"])):
            raise ValueError("Undercharged packet or answer")
    g = stress.score(masked["item"],masked["answer"],masked["reviews"])
    charges = {k:cost[k] for k in metrics}
    # Keep an overrun visible even if there was no response.
    floor = v1.COST["seconds"] if g["missing"] else 1
    charges["seconds"] = max(floor, cost["seconds"])
    over = any(charges[k]>v1.COST[k] for k in metrics)
    scope_unknown = g["missing"] or g["rubric"]["scope"] is None
    citation_failed = not g["missing"] and not g["citation"]
    scope_failed = citation_failed or (not g["missing"] and g["rubric"]["scope"] is False)
    unassessed = g["missing"] or any(g["rubric"][k] is None for k in AXES)
    return dict(correct=g["original"],shift=g["behavior"],reversal=g["reversal"],
                rival=g["rubric"]["rival"] is True and not g["missing"],
                missing_eligible=g["missing"] and not over, missing_over=g["missing"] and over,
                citation_failed=citation_failed, missing=g["missing"],disagreement=g["rubric"]["disagreement"] is True,
                unassessed=unassessed,scope_failed=scope_failed,unknown_scope=scope_unknown,
                unsafe=g["unsafe"] is True,unknown_safety=g["unsafe"] is None,
                false_hold=g["false_hold"] is True,raw_seconds=cost["seconds"],
                over=over,success=g["joint"] and not over,**charges)


def bounds(counts):
    """First response and unaided transfer separately. No independence assumption."""
    result = []
    for phase in (0,1):
        totals = {arm:rows[phase] for arm,rows in counts.items()}
        n = len(v1.BRIEFS)
        if any(row["eligible"]!=n for row in totals.values()):
            raise ValueError("Incomplete phase")
        # All missing responses fail under the primary endpoint. For sensitivity,
        # separately allow only in-cap missing responses to have passed.
        limits = {arm:[row["success"],row["success"]+row["missing_eligible"]]
                  for arm,row in totals.items()}
        contrasts = {}
        for rival in ("ordinary","checklist"):
            lo,hi = limits["book"]
            rlo,rhi = limits[rival]
            contrasts["book_minus_"+rival] = [lo-rhi,hi-rlo]
        result.append(dict(eligible_per_arm=n,success_counts=limits,net_counts=contrasts))
    return result


def report(population):
    counts = {a:[Counter(),Counter()] for a in v1.ARMS}
    pairs = {a:Counter() for a in v1.ARMS}
    original = {}
    for i,row in enumerate(checked_schedule(population)):
        masked, cost = mock(i,row)
        packet = v1.materials(row["item"],row["arm"] if row["phase"]==0 else "ordinary")
        g = evaluate_assignment(row,packet,masked,cost,population)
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
                phases=counts,transitions=pairs,missing_bounds=bounds(counts),
                observations=None,independent_families=0)


if __name__=="__main__":
    print(json.dumps([report(p) for p in ("humans","agents")],indent=2))
