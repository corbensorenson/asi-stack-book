"""Independent paper answer sheet. No planner, policy callbacks or service imports."""
import json
from notice_game import validate, INPUTS, REVISION, VERSION

PINE = ["Return orders within 30 days.","Return orders within 45 days.","Unlimited returns."]
MENU = [PINE,["Retours sous 14 jours.","Retours sous 21 jours."],
        ["Returns by appointment.","No returns accepted."],[],PINE]
NAMES = ["Pine English web","Pine French print","Cedar English web","Cedar French web","Pine English kiosk"]


def check(actual, wanted, where):
    if json.dumps(actual,sort_keys=True)!=json.dumps(wanted,sort_keys=True):
        raise ValueError(f"{where} expected {wanted!r}")


def recount(run,s,order):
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
            move = next(actions,None)
            if type(move)!=list or len(move)!=2 or type(move[1])!=int or move[1] not in [0,*available]:
                raise ValueError(obs+" illegal choice")
            v = move[1]
            check(move,[obs,v if order=="custom" else available[-1 if order=="reverse" else 0]],obs)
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


def verify(item, assigned=None):
    try:
        check(sorted(item),sorted("exercise revision inputs settings run baseline prediction first".split()),"fields")
        check([item["exercise"],item["revision"],item["inputs"]],[VERSION,REVISION,INPUTS],"version")
        s = item["settings"]
        validate(s)
        if assigned is not None:
            check(s,assigned,"assignment")
        if item["prediction"] not in ["unspecified","none",*NAMES]:
            raise ValueError("Unknown prediction")
        recount(item["run"],s,s["order"])
        recount(item["baseline"],s,s["baseline"])
        check(item["first"],next((a["id"] for a,b in zip(item["run"]["rows"],item["baseline"]["rows"])
                                  if a!=b),None),"first change")
    except (KeyError,TypeError,IndexError,AttributeError) as error:
        raise ValueError("Malformed run") from error
