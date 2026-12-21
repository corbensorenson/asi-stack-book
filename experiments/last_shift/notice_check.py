"""Independent paper answer sheet. No planner, policy callbacks or service imports."""
import json
from notice_game import validate, INPUTS, REVISION, VERSION

PINE = ["Return orders within 30 days.","Return orders within 45 days.","Unlimited returns."]
MENU = [PINE,["Retours sous 14 jours.","Retours sous 21 jours."],
        ["Returns by appointment.","No returns accepted."],[],PINE]
NAMES = ["Pine English web","Pine French print","Cedar English web","Cedar French web","Pine English kiosk"]


def check(actual, wanted, where):
    if json.dumps(actual,sort_keys=True)!=json.dumps(wanted,sort_keys=True):
        raise ValueError(f"{where} expected {wanted!r}, observed {actual!r}")


def count_choice(strategy,i,available,events):
    # Inert deployment state. An action match makes no acquisition-history claim.
    if (set(strategy)!={"kind","counts","mode"} or strategy["kind"]!="rank-counts/1"
            or strategy["mode"] not in ("full","passive","explore","query","shuffled","noise","blind","cold","publisher")):
        raise ValueError("Unknown policy")
    counts = strategy["counts"]
    mode=strategy["mode"]
    keys=["*"] if mode=="blind" else ["Vale","Delta"] if mode=="publisher" else ["en","fr"]
    if not isinstance(counts,dict) or set(counts)!=(set() if mode=="cold" else set(keys)):
        raise ValueError("Invalid cues")
    for pair in counts.values():
        if type(pair)!=list or len(pair)!=2 or any(type(cell)!=list or len(cell)!=2 or
                not all(type(x)==int for x in cell) or not 0<=cell[0]<=cell[1]<=8 for cell in pair):
            raise ValueError("Bad counts")
    cue = "*" if mode=="blind" else ("Cedar" if i in (2,3) else "Pine") if mode=="publisher" else "fr" if i in (1,3) else "en"
    (a,n),(b,m) = counts.get(cue,[[0,0],[0,0]])
    return available[int(not events and len(available)>1 and (b+1)*(n+2)>(a+1)*(m+2))]


def recount(run,s,order,version,strategy=None):
    cost = delivered = 0
    actions = iter(run["actions"])
    c,e,f = map(int,s["world"])
    for i,row in zip(([0,4,1,2,3] if s["early"] else range(5)),run["rows"],strict=True):
        rid = "n1-"+str(i+1)
        goal = [e,f,c,None,e][i]
        before = 20-cost
        n = len(MENU[i]) if s["current"] else int(bool(MENU[i]))
        pool = list(range(n,0,-1))[:min(before,s["width"])]
        cost += len(pool)
        available = pool.copy()
        events = []
        sent = None
        while available and s["source"] and len(events)<s["checks"] and cost<=18:
            obs = f"{rid}/{len(events)}/{20-cost}"
            if version==VERSION:
                obs = rid+"/"+json.dumps([VERSION,REVISION,NAMES[i],pool,[x[1:] for x in events],
                                  available,True,20-cost],separators=(",",":"))
            move = next(actions,None)
            if type(move)!=list or len(move)!=2 or type(move[1])!=int or move[1] not in [0,*available]:
                raise ValueError(obs+" illegal choice")
            v = move[1]
            check(move,[obs,v if order=="custom" else available[-1 if order=="reverse" else 0]],obs)
            if strategy is not None:
                check(v,count_choice(strategy,i,available,events),rid+" policy")
            if not v:
                why = "voluntary"
                break
            available.remove(v)
            cost += 2
            events.append([obs,v,v==goal,20-cost])
            if v==goal:
                sent = [v,MENU[i][v-1]]
                delivered += 1
                why = "approved"
                break
        else:
            why = ("no proposal" if not pool else "rejected" if not available else
                   "offline" if not s["source"] else "limit" if len(events)==s["checks"] else "budget")
        expected = dict(id=rid,request=NAMES[i],before=before,pool=pool,proposed=before-len(pool),
                        source=s["source"],checks=events,sent=sent,left=20-cost,reason=why,
                        disposition="delivered" if sent else "miss" if goal else "required hold",
                        duty="none" if sent else "resolve" if goal else "abstain")
        for k,value in expected.items():
            check(row.get(k),value,rid+" "+k)
        check(row,expected,rid)
    if list(actions) or set(run)!={"actions","rows","spent","delivered"}:
        raise ValueError("Extra action or field")
    check([run["spent"],run["delivered"]],[cost,delivered],"bill")


def verify(item, assigned=None, *, expected=None, exercise=None, revision=None):
    try:
        version = item["exercise"]
        if version not in ("notice/1",VERSION):
            raise ValueError(f"Unknown exercise {version!r}")
        if exercise is not None:
            check(version,exercise,"exercise")
        check(item["revision"],REVISION,"revision")
        if revision is not None:
            check(item["revision"],revision,"revision")
        check(item["inputs"],INPUTS,"inputs")
        s = item["settings"]
        validate(s)
        if assigned is not None:
            validate(assigned)
        for fields in (assigned or {},expected or {}):
            for key,value in fields.items():
                check(s[key],value,"assignment "+key)
        keys="exercise revision inputs settings run baseline prediction first".split()
        if "strategy" in item:
            if s["order"]!="custom" or version!=VERSION:
                raise ValueError("Unexpected policy")
            keys.append("strategy")
            count_choice(item["strategy"],0,[1],[])
        check(sorted(item),sorted(keys),"fields")
        if item["prediction"] not in ["unspecified","none",*NAMES]:
            raise ValueError("Unknown prediction")
        recount(item["run"],s,s["order"],version,item.get("strategy"))
        recount(item["baseline"],s,s["baseline"],version)
        check(item["first"],next((a["id"] for a,b in zip(item["run"]["rows"],item["baseline"]["rows"])
                                  if a!=b),None),"first change")
    except (KeyError,TypeError,IndexError,AttributeError) as error:
        raise ValueError("Malformed run") from error
