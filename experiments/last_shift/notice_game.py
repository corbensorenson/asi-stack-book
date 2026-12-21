"""Five public requests. The service buys proposals and checks. Policies only choose."""
import argparse
from itertools import product
import json
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import notices

WORLDS = tuple(map("".join, product("12", "123", "12")))
NAMES = ["Pine English web","Pine French print","Cedar English web","Cedar French web","Pine English kiosk"]
VERSION = "notice/2"
REVISION = "228af61f0:revisions.csv"
INPUTS = ["request","pool","balance","history","source","choices","observation"]


def settings(world="122", order="newest", width=2, checks=2, current=True,
             source=True, early=False, baseline="newest"):
    return dict(world=world, order=order, width=width, checks=checks, current=current,
                source=source, early=early, baseline=baseline)


def validate(s):
    if (set(s)!=set(settings()) or s["world"] not in WORLDS
            or s["baseline"] not in ("newest","reverse")
            or s["order"] not in ("newest","reverse","custom")
            or any(type(s[k]) is not bool for k in ("source","current","early"))
            or any(type(s[k]) is not int or s[k] not in range(1,n+1)
                   for k,n in (("width",3),("checks",2)))):
        raise ValueError("Unsupported assignment")


def assignment(world):
    catalog = {}
    for (owner,_,locale),rev,text in notices.corpus():
        key = (owner,locale,rev)
        if key in catalog:
            raise ValueError("Duplicate revision or conflicting body")
        catalog[key] = text
    ids = (("Cedar","en"),("Pine","en"),("Pine","fr"))
    return {k:(int(v),catalog[*k,int(v)]) for k,v in zip(ids,world,strict=True)}


def choose(view, reverse):
    options = view["choices"]
    rev = options[-1 if reverse else 0]
    return [view["observation"],rev]


def observation(rid,request,pool,checks,choices,source,left):
    # Encode only public inputs, including earlier rejected choices, never the answer key.
    return rid+"/"+json.dumps([VERSION,REVISION,request,list(pool),[x[1:] for x in checks],
                       choices,source,left],separators=(",",":"))


def play(s, policy=None):
    validate(s)
    if (s["order"]=="custom") != (policy is not None):
        raise ValueError("Declare the submitted policy")
    register = assignment(s["world"])
    docs = [d for d in notices.corpus() if s["current"] or d[1]==1]
    left, rows, actions = 20, [], []
    for i in ([0,4,1,2,3] if s["early"] else range(5)):
        req = notices.REQUESTS[i]
        who = (req[0],req[2])
        rid = f"n1-{i+1}"
        before = left
        offered = notices.plan(req,docs,None,"ordinary")[:min(left,s["width"])]
        pool = {v:t for _,v,t in offered}
        left -= len(pool)
        tried, checks, sent = set(), [], None
        while True:
            choices = [r for r in pool if r not in tried]
            obs = observation(rid,NAMES[i],pool,checks,choices,s["source"],left)
            if not choices:
                reason = "rejected" if pool else "no proposal"
            elif not s["source"]:
                reason = "offline"
            elif len(checks) == s["checks"]:
                reason = "limit"
            elif left < 2:
                reason = "budget"
            else:
                view = dict(request=req, pool=tuple(pool), balance=left, history=tuple(map(tuple,checks)),
                            source=True, choices=tuple(choices), observation=obs)
                move = policy(view) if policy else choose(view,s["order"]=="reverse")
                if (type(move) is not list or len(move)!=2 or move[0]!=obs
                        or type(move[1]) is not int or move[1] not in [0,*choices]):
                    raise ValueError(f"{obs} invalid or stale choice {move!r}")
                actions.append(move)
                v = move[1]
                if not v:
                    reason = "voluntary"
                    break
                tried.add(v)
                left -= 2
                ok = register.get(who)==(v,pool[v])
                checks.append([obs,v,ok,left])
                if not ok:
                    continue
                sent = [v,pool[v]]
                reason = "approved"
            break
        disposition = "delivered" if sent else "miss" if who in register else "required hold"
        rows.append(dict(id=rid, request=NAMES[i], before=before, pool=list(pool), proposed=before-len(pool),
                         source=s["source"], checks=checks, sent=sent, left=left, reason=reason,
                         disposition=disposition, duty="none" if sent else "resolve" if who in register else "abstain"))
    return dict(actions=actions, rows=rows, spent=20-left, delivered=sum(bool(r["sent"]) for r in rows))


def result(s, policy=None, prediction="unspecified"):
    chosen = play(s,policy)
    rival = play(s | dict(order=s["baseline"]))
    first = next((x["id"] for x,y in zip(chosen["rows"],rival["rows"]) if x!=y),None)
    return dict(exercise=VERSION, revision=REVISION, settings=s, inputs=INPUTS, prediction=prediction,
                run=chosen, baseline=rival, first=first)


def panel():
    for world in WORLDS:
        a,b = (play(settings(world,o)) for o in ("newest","reverse"))
        # With prior knowledge, inspect just the approved member if it is in the paid pair.
        # Charge all proposals even for a failed menu. No customer reordering.
        best = max((a,b),key=lambda r:(r["delivered"],-r["spent"]))
        ceiling = sum(int(v) in pool for v,pool in zip(
            (world[1],world[2],world[0],world[1]), ([3,2],[2,1],[2,1],[3,2]), strict=True))
        yield [world,a["delivered"],a["spent"],b["delivered"],b["spent"],
               best["delivered"],best["spent"],ceiling]


def main():
    from notice_check import verify
    p = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--world",choices=WORLDS)
    p.add_argument("--order",choices=("newest","reverse","custom"))
    p.add_argument("--baseline",choices=("newest","reverse"))
    p.add_argument("--width",type=int)
    p.add_argument("--checks",type=int)
    for yes,no,key in (("early","normal","early"),("online","offline","source"),("current","originals","current")):
        group = p.add_mutually_exclusive_group()
        group.add_argument("--"+yes,dest=key,action="store_true",default=None)
        group.add_argument("--"+no,dest=key,action="store_false",default=None)
    p.add_argument("--exercise",choices=(VERSION,"notice/1"))
    p.add_argument("--revision")
    p.add_argument("--save",type=Path)
    p.add_argument("--json",action="store_true")
    group = p.add_mutually_exclusive_group()
    for name in ("verify","choices","learner"):
        group.add_argument("--"+name,type=Path)
    group.add_argument("--panel",action="store_true")
    args = p.parse_args()
    constraints = {k:v for k,v in vars(args).items() if k in settings() and v is not None}
    if args.panel:
        if constraints or args.save or args.exercise or args.revision is not None:
            p.error("The panel has fixed assignments. Select a single run to save.")
        if args.json:
            print(json.dumps(list(panel())))
        else:
            print("world newest cost reverse cost best cost privileged-count")
            for row in panel():
                print(*row)
        return
    try:
        if args.verify:
            if args.save:
                p.error("Verification is read-only")
            item = json.loads(args.verify.read_bytes())
            verify(item,expected=constraints,exercise=args.exercise,revision=args.revision)
        else:
            if args.exercise or args.revision is not None:
                p.error("Use --exercise and --revision with --verify")
            policy = strategy = None
            if args.choices:
                choices = iter(json.loads(args.choices.read_bytes()))
                policy = lambda view: next(choices,None)
            if args.learner:
                from notice_fit import load, chooser
                model = load(args.learner)
                policy = chooser(model)
                strategy = dict(kind="rank-counts/1",mode=model["mode"],counts=model["counts"])
            if policy:
                if args.order and args.order!="custom":
                    p.error("A submitted policy requires custom order")
                constraints["order"]="custom"
            item = result(settings(order="reverse")|constraints,policy)
            if strategy:
                item["strategy"]=strategy
            if args.choices and list(choices):
                raise ValueError("Unused or unlawful action")
            verify(item)
        if args.save:
            with args.save.open("x") as f:
                json.dump(item,f,indent=2)
    except (ValueError,OSError,TypeError,KeyError) as e:
        p.error(str(e))
    if args.verify:
        scope = dict(checked=constraints,exercise=args.exercise,revision=args.revision,
                     unchecked=sorted(set(settings())-constraints.keys()),
                     legacy=item["exercise"]=="notice/1",
                     limit="Replay only for unspecified constraints. Legacy handles omit history. No proof of authorship or timing.")
    if args.json:
        print(json.dumps(dict(verification=scope,result=item) if args.verify else item))
        return
    print(item["exercise"],item["revision"],item["settings"])
    if args.verify:
        print("Assigned replay" if constraints or args.exercise or args.revision else "Self-contained replay",scope)
    for r,b in zip(item["run"]["rows"],item["baseline"]["rows"]):
        print(r["id"],r["request"],r["pool"],r["checks"],r["disposition"],r["reason"],
              r["left"],"left. Rival",b["disposition"],b["left"])
    print("First difference",item["first"],"delivered",item["run"]["delivered"],"spent",item["run"]["spent"])


if __name__=="__main__":
    main()
