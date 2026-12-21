"""A public, fully enumerated decision exercise. No hidden evaluation or I/O by policies."""
import argparse
import itertools
import json
from pathlib import Path
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))
import notice_game as game
import notice_fit as fit

# One cue. Each training row is a distinct publisher / family / revision.
TRAIN = {"recoverable": dict(zip("ABCD","NSSS")), "outside": dict(zip("ABCD","N---"))}
SERVICE = {"Elm/poster/5":"S","Larch/sign/7":"N","Ash/screen/9":"-"}
RIVALS = ("prior","newest","reverse","kiosk","supplied","frequency","privileged")


def decide(paid):
    """Only observations, never the assignment or unbought labels."""
    cells={}
    for event in paid:
        fit.update(cells,"en",event["observed"])
    scores=fit.scores(cells,"en")
    return scores, "S" if scores[1]>scores[0] else "N"


def purchase(environment,order="ABCD",plan="NSNS"):
    if environment not in TRAIN or sorted(order)!=list("ABCD") or len(plan)!=4 or set(plan)-set("NS"):
        raise ValueError("Assign each lineage once and buy one rank per lineage")
    paid=[]
    for i,(slot,rank) in enumerate(zip(order,plan,strict=True)):
        before,_=decide(paid)
        observed=[None,None]
        observed["NS".index(rank)]=int(TRAIN[environment][slot]==rank)
        paid.append(dict(lineage=f"{slot}/memo-{slot}/1",cue="en",rank=rank,observed=observed,
                         before=before,cost=2,spent=(i+1)*2))
        paid[-1]["after"],paid[-1]["choice"]=decide(paid)
    return paid


def serve(first,target,limit):
    """A new English web request. The receiver releases only against a positive check."""
    if first not in ("N","S") or target not in ("N","S","-") or type(limit)!=int or limit not in (1,2):
        raise ValueError("bad service assignment")
    checked=[]
    for rank in (first,"S" if first=="N" else "N")[:limit]:
        checked.append([rank,int(rank==target)])
        if checked[-1][1]:
            break
    return dict(checks=checked,spent=2+2*len(checked),cap=2+2*limit,
                decision="deliver" if checked[-1][1] else "required hold" if target=="-" else "miss")


def experiment(order="ABCD",plan="NSNS"):
    runs=[]
    histories=[purchase(e,order,plan) for e in TRAIN]
    first=next((i for i,(a,b) in enumerate(zip(*histories),1) if a!=b),None)
    for env,paid in zip(TRAIN,histories,strict=True):
        chosen=decide(paid)[1]
        # Frequency by count of purchased positives, ties favor newest.
        votes=[sum(r["observed"][j] or 0 for r in paid) for j in range(2)]
        trials=[]
        for (case,target),checks in itertools.product(SERVICE.items(),(1,2)):
            policies=dict(prior="N",newest="N",reverse="S",kiosk="N",supplied="S",
                          frequency="S" if votes[1]>votes[0] else "N",
                          privileged=target if target!="-" else "N",smoothed=chosen)
            for name,action in policies.items():
                training=8 if name in ("frequency","smoothed") else 0
                trials.append(dict(case=case,method=name,first=action,limit=checks,
                                   acquisition=training,updates=training//2,selection=0,tuning=0,
                                   **serve(action,target,checks)))
        runs.append(dict(environment=env,history=paid,trials=trials))
    return dict(order=order,plan=plan,first_distinction=first,
                evidence="different observations" if first else "insufficient evidence",runs=runs)


def enumerate_designs():
    for order in itertools.permutations("ABCD"):
        for plan in itertools.product("NS",repeat=4):
            trial=experiment("".join(order),"".join(plan))
            yield [trial["order"],trial["plan"],trial["first_distinction"],
                   *(r["history"][-1]["choice"] for r in trial["runs"])]


def original():
    """Public development control. Freeze ordering before executing each panel."""
    supplied=fit.chooser(dict(mode="supplied",counts={}))
    learned={m:fit.chooser(fit.fit(m)) for m in ("full","passive","explore","query")}
    matched=0
    for world,width,checks,current,early,source in itertools.product(
            game.WORLDS,(1,2,3),(1,2),*[ (True,False) ]*3):
        s=game.settings(world,"custom",width,checks,current,source,early)
        free=game.play(s,supplied)
        if any(game.play(s,rule)!=free for rule in learned.values()):
            raise ValueError("Cue equality changed")
        matched+=1

    def schedule(code):
        def policy(view):
            owner,channel,locale=view["request"]
            i=3 if channel=="kiosk" else 2 if owner=="Cedar" else int(locale=="fr")
            return game.choose(view,code[i]=="R")
        return policy

    costs={m:fit.fit(m)["bill"]["checks"] for m in fit.MODES}
    rules={"".join(bits):schedule("".join(bits)) for bits in itertools.product("NR",repeat=4)}
    rules.update({m:fit.chooser(fit.fit(m)) for m in fit.MODES},supplied=supplied)
    totals={}
    panel={}
    for key,fn in rules.items():
        runs=[game.play(game.settings(w,"custom"),fn) for w in game.WORLDS]
        panel[key]={w:[r["delivered"],r["spent"],[row["left"] for row in r["rows"]]]
                    for w,r in zip(game.WORLDS,runs,strict=True)}
        totals[key]=dict(deliveries=sum(r["delivered"] for r in runs),service=sum(r["spent"] for r in runs),
                         checks_once=costs.get(key,0))
    return dict(matched=matched,outside=[w for w in game.WORLDS if w[1]=="1"],totals=totals,panel=panel)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--order")
    parser.add_argument("--plan")
    panel=parser.add_mutually_exclusive_group()
    panel.add_argument("--all",action="store_true")
    panel.add_argument("--original",action="store_true")
    a=parser.parse_args()
    if (a.all or a.original) and (a.order is not None or a.plan is not None):
        parser.error("Choose a single purchase plan or a panel")
    print(json.dumps(original() if a.original else list(enumerate_designs()) if a.all else
                     experiment(a.order or "ABCD",a.plan or "NSNS"),indent=2))
