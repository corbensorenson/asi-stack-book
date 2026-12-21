"""Learn just the first inspection. Invented publishers and paid feedback only."""
import argparse
import json
from pathlib import Path
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))
from notice_game import result, settings
from notice_check import verify

# Each demonstration concerns a different revision lineage. Neither Pine nor
# Cedar participates. The archive name is a perfect shortcut during fitting.
TRAIN = (("Vale","returns","en",1),("Delta","tickets","fr",0),
         ("Vale","passes","en",1),("Delta","licenses","fr",0))
MODES = ("full","passive","explore","query","shuffled","noise","blind","cold","publisher")


def update(counts, cue, labels):
    pair = counts.setdefault(cue,[[0,0],[0,0]])
    for arm,value in zip(pair,labels,strict=True):
        if value is not None:
            arm[0] += int(value)
            arm[1] += 1


def scores(state, cue):
    # Beta(1,1) smoothing leaves unobserved cells at one half.
    return [(wins+1)/(n+2) for wins,n in state.get(cue,[[0,0],[0,0]])]


def fit(mode="full"):
    if mode not in MODES:
        raise ValueError("Unknown experiment")
    state,history = {},[]
    for i,(press,doc,language,win) in enumerate(TRAIN if mode!="cold" else ()):
        cue = "*" if mode=="blind" else press if mode=="publisher" else language
        before = scores(state,cue)
        inspected = [0,1]
        if mode=="passive":
            inspected = [0]
        elif mode=="explore":
            inspected = [i%2]
        elif mode=="query":
            inspected = [min(range(2),key=lambda j:state.get(cue,[[0,0],[0,0]])[j][1])]
        if mode=="shuffled":
            win = TRAIN[(i+1)%len(TRAIN)][3]
        if mode=="noise":
            win = int(i>=2)
        labels = [win==j if j in inspected else None for j in range(2)]
        update(state,cue,labels)
        history.append(dict(lineage=[press,doc,1],feature=cue,labels=labels,
                            before=before,after=scores(state,cue)))
    n = sum(x is not None for h in history for x in h["labels"])
    return dict(task="notice-order/v1",role="return-v1",features=["publisher","locale","pool rank"],
                actions=["newest","second","remaining","hold"],tie="newest",
                invalidate="role or ordering contract changes",mode=mode,counts=state,
                paid=history,bill=dict(labels=n,checks=2*n,fit_updates=n,tuning=0,selection=0))


def load(path):
    data = json.loads(path.read_bytes())
    if not isinstance(data,dict) or "mode" not in data or not data.get("task")=="notice-order/v1":
        raise ValueError("Wrong learner")
    # Reconstruct only the finite public paid record. No inference-time refit.
    if json.dumps(data,sort_keys=True)!=json.dumps(fit(data["mode"]),sort_keys=True):
        raise ValueError("Stale role or altered history")
    return data


def chooser(model):
    def decide(view):
        press,_,language = view["request"]
        mode = model["mode"]
        cue = "*" if mode=="blind" else press if mode=="publisher" else language
        a,b = scores(model["counts"],cue)
        second = language=="en" if mode=="supplied" else b>a
        if view["history"] or len(view["choices"])<2:
            second = False
        return [view["observation"],view["choices"][int(second)]]
    return decide


def compare():
    for world in ("122","132","211","231","112"):
        for mode in ("newest","reverse","supplied",*MODES):
            fixed = mode in ("newest","reverse")
            model = (fit("cold")|dict(mode=mode)) if fixed or mode=="supplied" else fit(mode)
            record = result(settings(world,mode if fixed else "custom"),None if fixed else chooser(model))
            verify(record)
            r = record["run"]
            yield dict(world=world,method=mode,fit=model["bill"],delivered=r["delivered"],
                       false_releases=0,spent=r["spent"],spare_checks=(20-r["spent"])//2,
                       misses=[(x["id"],x["reason"]) for x in r["rows"] if not x["sent"]],
                       first=record["first"])


# A single pending delivery. Persist only accepted event prefixes, plus denials.
# On restart the operator recovers authority by replay, never by trusting a flag.
def recover(events, model, loss="none"):
    if loss not in ("none","inference","file","source","fallback","both"):
        raise ValueError("Unknown loss")
    epoch, left, proposed, approved, intent, receipt = 1, 8, None, None, None, None
    ledger = []
    for action in events:
        reason = None
        if action=="propose" and proposed is None and intent is None:
            if loss=="both":
                reason = "no route"
            else:
                view = dict(request=("Pine","web","en"), choices=[3,2],history=[],observation="pending")
                proposed = 3 if loss in ("file","inference") else chooser(model)(view)[1]
                left -= 2
        elif action=="change" and epoch==1 and not intent:
            epoch, approved = 2, None
        elif action=="check" and proposed and not intent and left>=2:
            if loss=="source":
                reason = "no authority"
            else:
                left -= 2
                if proposed==(2 if epoch==1 else 3):
                    approved = (epoch,proposed)
                else:
                    proposed = 5-proposed
                    approved = None
                    reason = "rejected, try other"
        elif action=="send" and approved and not intent and loss!="source":
            intent = approved
        elif action=="lookup" and intent and not receipt:
            receipt = intent
        else:
            reason = "denied"
        ledger.append(dict(action=action,epoch=epoch,chosen=proposed,approved=approved,
                           sent=intent,receipt=receipt,reason=reason,left=left,
                           duty="closed" if receipt else "query receipt" if intent else "obtain current approval"))
    return ledger


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fit",choices=MODES,default="full")
    p.add_argument("--save",type=Path)
    p.add_argument("--resume",type=Path)
    p.add_argument("--history",type=Path)
    p.add_argument("--next",nargs="+",choices=["propose","check","change","send","lookup"])
    p.add_argument("--loss",default="none")
    args = p.parse_args()
    model = load(args.resume) if args.resume else fit(args.fit)
    if args.save:
        with args.save.open("x") as f:
            json.dump(model,f,indent=2)
    if args.next:
        past = json.loads(args.history.read_bytes()) if args.history else []
        actions = [r["action"] for r in past]
        if json.loads(json.dumps(recover(actions,model,args.loss)))!=past:
            raise ValueError("Unverified prefix")
        print(json.dumps(recover(actions+args.next,model,args.loss),indent=2))
    elif not args.save:
        for r in compare():
            print(json.dumps(r))


if __name__=="__main__":
    main()
