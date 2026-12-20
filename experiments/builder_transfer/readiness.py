"""Exercise a frozen rule on synthetic summaries and audit both closed admissions."""
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import policy

ROOT=Path(__file__).resolve().parent
EXPECTED = {"favorable":"lesson", "cheaper":"checklist", "null":"descriptive tie",
            "harm":"repair", "saturated":"ceiling", "missing":"unmeasured",
            "loss":"insufficient", "uncertain":"imprecise", "scope":"repair",
            "dissent":"insufficient", "overlap":"contaminated", "cost":"repair"}


def panel(kind):
    """Simulated fractions only. The row count probes precision code, never a power claim."""
    def value(joint,cost):
        return dict(joint=joint,cost=cost,missing=0,scope=0,unsafe=0,over=0)
    if kind=="missing":
        return []
    if kind not in EXPECTED:
        raise ValueError("Unknown fixture")
    scores={"null":(.6,.6,.6),"saturated":(1,1,1),"cheaper":(.4,.8,.8)}.get(kind,(.4,.5,.8))
    rows=[]
    for i in range(8 if kind=="uncertain" else 4000):
        row=dict(family=i+1,contaminated=kind=="overlap" and i==0,
                 disagreement=.12 if kind=="dissent" else 0,
                 **{arm:value(q,cost) for arm,q,cost in zip(policy.ARMS,scores,(.6,.45,.9))})
        if i==0 and kind in ("harm","scope","cost"):
            row["book"][{"harm":"unsafe","scope":"scope","cost":"over"}[kind]]=1
        if kind=="loss":
            row["book"]["missing"]=.15
        rows.append(row)
    return rows


def review(record):
    if set(record)!={"agents","humans","design_revision"} or record["design_revision"]!="3a930c6907c42818152387603ad597278fb47b01":
        raise ValueError("Need the two matched design records")
    result={}
    for group in ("agents","humans"):
        item=record[group]
        if item["outcome"]!="unmeasured" or item["observations"] is not None:
            raise ValueError("Rehearsal cannot process real outcomes")
        if (len(item["checks"])!=5 or [r[0] for r in item["checks"]]!=["ready"]+["missing"]*4
                or not all(len(r)==5 and all(str(t).strip() for t in r) for r in item["checks"])):
            raise ValueError("Missing prerequisites, owners or restart evidence")
        trials={k:policy.decide(panel(k),rehearsal=k!="missing") for k in EXPECTED}
        if trials!=EXPECTED:
            raise ValueError("Incorrect rule result")
        result[group]=dict(outcome=policy.decide([]),decision="pending",adoption=False,synthetic=trials)
    return result


if __name__=="__main__":
    print(json.dumps(review(json.loads((ROOT/"admission.json").read_bytes())),indent=2))
