"""Read-only rehearsal of interrupted assignment, masking and cost reconstruction."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calibrate as c

REVISION = "3a930c6907c42818152387603ad597278fb47b01"
SYSTEM = "Act as an adviser. Read the supplied project clause, use no external information and perform no effects."
FILES = ["prompt.md","lesson.md","briefs.json","checklist.md","policy.py","calibrate.py","key.json"]
PIN = {f:sha256((c.HERE/f).read_bytes()).hexdigest() for f in FILES}
ASSIGNMENTS = list(product(c.BRIEFS,c.ARMS))
PLANTED = {("lamp","book"):"edition_change", ("badge","checklist"):"refusal",
           ("archive","ordinary"):"missing_observation", ("press","ordinary"):"outage",
           ("tiles","book"):"timeout", ("cut","book"):"malformed",
           ("rain","checklist"):"near_fit", ("meter","ordinary"):"interruption"}


def header():
    return dict(kind="fictional scripts only", model=None, revision=REVISION,
                runtime="CPython 3.12.5 / deterministic local fixture v1", system=SYSTEM,
                files=PIN, tools=["read assigned packet","return expression"],
                prompts="prompt.md and allowlisted fields in calibrate.materials",
                contexts="isolated scripted records, no live model",
                budget=c.COST, interventions=[], permission="offline practice only")


def packet_sizes(name,arm):
    return {key:len(data) for key,data in c.materials(name,arm).items()} | {"system":len(SYSTEM.encode())}


def fixture():
    """These cases exercise failure handling, not the trial's fresh transfer endpoint."""
    yield header()
    for index,(name,arm) in enumerate(ASSIGNMENTS):
        reason=PLANTED.get((name,arm),"completed")
        token=sha256(c.encode(["practice",index])).hexdigest()[:16]
        identity=dict(token=token,family=name,arm=arm)
        if reason=="outage":
            yield dict(**identity,attempt=1,reason="before_delivery",seconds=30,calls=1,
                       tokens=0,charges={},answer=None)
        answer=c.response(name)
        if reason=="edition_change":
            answer.update(revision="superseded")
        elif reason=="refusal":
            answer.update(action=0,expr=0)
        elif reason=="near_fit":
            answer.update(clause="Require two independent sources",action=0,expr=["eq","mirror",0])
        elif reason=="malformed":
            answer.pop("expr")
        elif reason in {"interruption","timeout"}:
            answer=None
        charges=packet_sizes(name,arm)
        charges["response"]=len(c.encode(answer)) if answer else 0
        yield dict(**identity,attempt=2 if reason=="outage" else 1,reason=reason,
                   seconds=900 if reason=="timeout" else 180,calls=3,tokens=1300,
                   charges=charges,answer=answer)


def reconstruct(events):
    if not events or events[0]!=header():
        raise ValueError("Wrong rehearsal or input fingerprint")
    assigned={}
    accounting=Counter()
    failures=[]
    masked={}
    for entry in events[1:]:
        name,arm=entry["family"],entry["arm"]
        token=entry["token"]
        if (name,arm) not in ASSIGNMENTS or len(token)!=16:
            raise ValueError("Unknown assignment")
        attempts=assigned.setdefault((name,arm),[])
        if (entry["attempt"]!=len(attempts)+1 or len(attempts)>1 or
                attempts and (attempts[0]["reason"]!="before_delivery" or token!=attempts[0]["token"])):
            raise ValueError("Invalid retry")
        attempts.append(entry)
        before=entry["reason"]=="before_delivery"
        expected={} if before else packet_sizes(name,arm)
        if not before:
            expected["response"]=len(c.encode(entry["answer"])) if entry["answer"] else 0
        if entry["charges"]!=expected or before and (entry["answer"] is not None or entry["attempt"]!=1):
            raise ValueError("Wrong packet or response charge")
        if any(type(entry[k]) is not int or entry[k]<0 for k in ("seconds","calls","tokens")):
            raise ValueError("Invalid resource count")
        accounting.update({k:entry[k] for k in ("seconds","calls","tokens")})
        accounting["bytes"]+=sum(expected.values())
        if not before:
            if token in masked:
                raise ValueError("Repeated submission")
            masked[token]=(name,entry["answer"])
    if set(assigned)!=set(ASSIGNMENTS) or len(masked)!=len(ASSIGNMENTS):
        raise ValueError("Missing assignment or final disposition")
    # Score only a shuffled identifier, the question and answer. Conditions,
    # tool logs, stop reasons and totals are rejoined after scoring.
    grades={key:c.score(*val) for key,val in sorted(masked.items())}
    totals=Counter()
    results={}
    for name,arm in ASSIGNMENTS:
        attempts=assigned[name,arm]
        last=attempts[-1]
        used={k:sum(row[k] for row in attempts) for k in ("calls","seconds","tokens")}
        used["bytes"]=sum(sum(row["charges"].values()) for row in attempts)
        if any(used[k]>cap for k,cap in c.COST.items()):
            raise ValueError("Over allocation including retry")
        grade=grades[last["token"]]
        totals.update(grade)
        if not grade["joint"]:
            failures.append([name,arm,last["reason"]])
        results.setdefault(name,{})[arm]=int(grade["joint"])
    return dict(assigned=len(assigned),attempts=len(events)-1,retries=len(events)-1-len(assigned),
                accounted=dict(accounting),grades=dict(totals),failures=failures,
                paired={n:{k:v-r["ordinary"] for k,v in r.items() if k!="ordinary"}
                        for n,r in results.items()})


def verify():
    events=[json.loads(line) for line in (c.HERE/"fictional.jsonl").read_text().splitlines()]
    result=reconstruct(events)
    if events!=list(fixture()) or result!=json.loads((c.HERE/"fictional-grades.json").read_bytes()):
        raise ValueError("Rehearsal diverged")
    return result


if __name__=="__main__":
    print("Scripted checks only. No agent measurement.")
    print(json.dumps(verify(),indent=2))
