"""Learn just the first inspection. Invented publishers and paid feedback only."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))
from notice_game import result, settings
from notice_check import verify, check_acquisition

# Each demonstration concerns a different revision lineage. Neither Pine nor
# Cedar participates. The archive name is a perfect shortcut during fitting.
TRAIN = (("Vale","returns","en",1),("Delta","tickets","fr",0),
         ("Vale","passes","en",1),("Delta","licenses","fr",0))
MODES = ("full","passive","explore","query","shuffled","noise","blind","cold","publisher","second")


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
        elif mode=="second":
            inspected = [1]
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
        cost=2*len(inspected)
        history.append(dict(task="notice-order/v2",slot=i+1,ranks=[j+1 for j in inspected],
                            cost=cost,cumulative=(history[-1]["cumulative"] if history else 0)+cost,
                            lineage=[press,doc,1],feature=cue,labels=labels,
                            before=before,after=scores(state,cue)))
    n = sum(x is not None for h in history for x in h["labels"])
    return seal(mode,state,history,n)


def checksum(data):
    return sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()


def seal(mode,state,history,n,task="notice-order/v2"):
    saved = dict(task=task,role="return-v1",features=["publisher","locale","pool rank"],
                actions=["newest","second","remaining","hold"],tie="newest",
                invalidate="role or ordering contract changes",mode=mode,counts=state,
                paid=history,bill=dict(labels=n,checks=2*n,fit_updates=n,tuning=0,selection=0))
    return saved | dict(checksum=checksum(saved))


def _load(path):
    data = json.loads(path.read_bytes())
    if not isinstance(data,dict) or "mode" not in data or data.get("task") not in ("notice-order/v1","notice-order/v2"):
        raise ValueError("Wrong learner")
    # Accidental damage check only. Grade actions separately even on a valid file.
    if data.pop("checksum",None)!=checksum(data) or data["mode"] not in MODES:
        raise ValueError("Stale role or altered history")
    check_acquisition(data)
    counts = {}
    n = 0
    for row in data["paid"]:
        cue = row["feature"]
        if row["before"]!=scores(counts,cue) or any(
                x is not None and type(x)!=bool for x in row["labels"]):
            raise ValueError("Invalid paid observation")
        update(counts,cue,row["labels"])
        n += sum(x is not None for x in row["labels"])
        if row["after"]!=scores(counts,cue):
            raise ValueError("Incorrect update")
    expected = seal(data["mode"],counts,data["paid"],n,data["task"])
    if checksum(data)!=expected["checksum"]:
        raise ValueError("Stale role, altered counts or bill")
    data = expected
    return data


def load(path):
    try:
        return _load(path)
    except (KeyError,TypeError,IndexError,AttributeError) as exc:
        raise ValueError("Malformed acquisition record") from exc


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
def recover(events, model, loss="none", prior=None, policy_id=None):
    if loss not in ("none","inference","file","source","fallback","both"):
        raise ValueError("Unknown loss")
    epoch, left, proposed, approved, intent, receipt = 1, 8, None, None, None, None
    correction = None
    # A fresh incident with the same visible Pine web request. No delivery authority crosses.
    case = dict(parent="n1-1",request=["Pine","web","en"],menu=[3,2],fresh_balance=8)
    policy = None
    ledger = []
    for event in events:
        action, unavailable = event if isinstance(event,tuple) else (event,loss)
        if unavailable not in ("none","inference","file","source","fallback","both"):
            raise ValueError("Unknown historical loss")
        reason = None
        if action=="propose" and proposed is None and intent is None:
            if unavailable=="both":
                reason = "no route"
            else:
                view = dict(request=("Pine","web","en"), choices=[3,2],history=[],observation="pending")
                if unavailable in ("file","inference"):
                    proposed = 3
                    policy = "fallback/newest"
                elif model is None:
                    if prior not in (2,3):
                        raise ValueError("Missing observed proposal")
                    proposed = prior
                    policy = policy_id
                else:
                    proposed = chooser(model)(view)[1]
                    policy = model["checksum"]
                left -= 2
        elif action=="change" and unavailable!="source" and not correction:
            if intent:
                correction=dict(parent=list(intent),epoch=epoch+1,duty="obtain fresh correction authority")
                epoch+=1
                approved=None
            elif epoch==1:
                epoch, approved = 2, None
            else:
                reason="denied"
        elif action=="check" and proposed and not approved and not intent and left>=2:
            if unavailable=="source":
                reason = "no authority"
            else:
                left -= 2
                if proposed==(2 if epoch==1 else 3):
                    approved = (epoch,proposed)
                else:
                    proposed = 5-proposed
                    approved = None
                    reason = "rejected, try other"
        elif action=="send" and approved and not intent and unavailable!="source":
            intent = approved
        elif action=="lookup" and intent and not receipt:
            receipt = intent
        else:
            reason = "denied"
        ledger.append(dict(case=case,policy=policy,correction=correction,
                           choice_basis="previous paid proposal, pending validation" if proposed and not approved and not intent else None,
                           action=action,loss=unavailable,epoch=epoch,chosen=proposed,approved=approved,
                           sent=intent,receipt=receipt,reason=reason,left=left,
                           duty="closed" if receipt else "query receipt" if intent else "send approved text" if approved else "obtain current approval"))
    return ledger


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fit",choices=MODES)
    p.add_argument("--save",type=Path)
    p.add_argument("--resume",type=Path)
    p.add_argument("--history",type=Path)
    p.add_argument("--next",nargs="+",choices=["propose","check","change","send","lookup"])
    p.add_argument("--loss",default="none")
    p.add_argument("--audit",type=Path)
    p.add_argument("--panel",action="store_true")
    args = p.parse_args()
    if args.audit:
        if args.save or args.fit or args.resume or args.history or args.next or args.panel or args.loss!="none":
            p.error("Audit requires only a saved state")
        model=load(args.audit)
        print(json.dumps(dict(state="consistent",history=check_acquisition(model),policy=model["checksum"],
                              limit="Without the public assignment history is unavailable. No signer or trusted clock.")))
        return
    if args.panel and (args.fit or args.resume or args.save or args.next or args.history or args.loss!="none"):
        p.error("The panel uses all modes without overrides")
    if args.history and not args.resume:
        p.error("Resume a saved policy with --history")
    if args.fit and args.resume or (args.history or args.loss!="none") and not args.next:
        p.error("Use one model and supply --next with history or loss")
    if not any((args.fit,args.save,args.resume,args.next)):
        for r in compare():
            print(json.dumps(r))
        return
    if args.loss in ("file","inference","both") and args.next:
        model = None
        if args.save:
            p.error("Cannot save an unavailable learner")
    else:
        model = load(args.resume) if args.resume else fit(args.fit or "full")
    if args.save:
        with args.save.open("x") as f:
            json.dump(model,f,indent=2)
    if args.next:
        past = json.loads(args.history.read_bytes()) if args.history else []
        if args.history and not past:
            p.error("Missing incident history")
        policy_id = next((r["policy"] for r in past if r["policy"]), None)
        actions = [(r["action"],r["loss"]) for r in past]
        prior = next((r["chosen"] for r in past if r["action"]=="propose" and r["chosen"]),None)
        if json.loads(json.dumps(recover(actions,model,args.loss,prior,policy_id)))!=past:
            raise ValueError("Unverified prefix")
        print(json.dumps(recover(actions+args.next,model,args.loss,prior,policy_id),indent=2))
    elif not args.save:
        print(json.dumps(model))


if __name__=="__main__":
    main()
