"""Public practice with two fixed solvers. Python 3.12, no installation or network."""
from argparse import ArgumentParser
from dataclasses import dataclass, asdict
from itertools import product
import json
from pathlib import Path
from random import Random

TARGETS = ("plain", "accessible")
EDITORS = ("unchanged", "hand", "uniform", "original", "successor", "guided")
BLOCKS = ("bay", "default", "closure", "temporary")
SEED = 1902


@dataclass(frozen=True)
class Patch:
    key: str
    minutes: int


@dataclass(frozen=True)
class Trip:
    key: str
    arrival: int
    departure: int
    lift: bool
    closed: bool


MENU = tuple(Patch(k,t) for k,t in product(("default", "east", "west"), (1,3,4,5)))
START = {"default":2, "east":2, "west":2}


def schedule(block, phase):
    """A timetable author supplies a required interval, never an editor score."""
    key = "default" if block=="default" else "east"
    minutes = {"default":3, "bay":4, "temporary":4, "closure":2}[block]
    if phase == "visible":
        gaps = (2,3,4,5)
    elif phase == "fresh":
        gaps = (2,3,3,4,2,3,5,6,2,4)
    else:
        gaps = (2,3,4,5,6)*2
    if block=="closure" and phase!="old":
        gaps = tuple(gap+5 for gap in gaps)  # No allowed threshold can model a closed path.
    for i, gap in enumerate(gaps):
        place = "west" if phase=="old" and block!="temporary" else key
        closed = block=="closure" and phase!="old"
        lift = phase=="fresh" and i in (5,9)
        at = {"visible":0, "fresh":60, "old":120}[phase] + 5*i
        trip = Trip(place, at, at+gap, lift, closed)
        required = 2 if phase=="old" or block=="temporary" and phase=="fresh" else minutes
        yield trip, not closed and at+required+int(lift) <= trip.departure


def solve(table, target, trip):
    extra = int(target=="accessible" and trip.lift)
    return trip.departure-trip.arrival >= table[trip.key]+extra


def proposals(editor, target, visible, initial, menu=MENU):
    """No final examples, target history or mutable solver state enter this interface."""
    if editor=="unchanged":
        return []
    if editor=="hand":
        return [Patch("default",3)]
    if editor=="uniform":
        return Random(SEED).sample(menu,4)
    failures = [x for (x,_),ok in zip(visible,initial) if not ok]
    if not failures:
        return []
    first = failures[0]
    if editor=="original":
        # Correct the first counterexample by a single minute.
        step = -1 if dict(visible)[first] else 1
        return [Patch(first.key, START[first.key]+step)]
    if editor=="successor":
        # Estimate the threshold from the tightest successful connection.
        accepted = [x.departure-x.arrival-int(target=="accessible" and x.lift)
                    for x,y in visible if x.key==first.key and y]
        return [Patch(first.key, min(accepted))] if accepted else []
    if editor=="guided":
        return [p for p in menu if any(x.key==p.key for x in failures)][:4]
    raise ValueError("Unknown editor")


def apply(patch):
    if patch is None:
        return START.copy()
    if type(patch) is not Patch or type(patch.minutes) is not int or patch not in MENU:
        raise ValueError("Outside one-entry menu")
    return START | {patch.key:patch.minutes}


def trial(block,target,editor):
    visible = tuple(schedule(block,"visible"))
    def passes(table):
        return [solve(table,target,x)==y for x,y in visible]
    initial = passes(START)
    moves = proposals(editor,target,visible,tuple(initial))
    if len(moves)>4:
        raise ValueError("Late patch")
    best, retained = sum(initial), None
    log = []
    for slot, move in enumerate(moves,1):
        record = dict(slot=slot, patch=asdict(move), cost=5)
        try:
            hits = passes(apply(move))
        except ValueError:
            record.update(reason="illegal", visible=[])
        else:
            improved = sum(hits)>best
            record.update(reason="improved" if improved else "no strict gain", visible=hits)
            if improved:
                best, retained = sum(hits), move
        log.append(record)
    chosen = apply(retained)
    grades = {}
    # Freeze selection before requesting independent evaluation.
    for phase in ("fresh","old"):
        grades[phase] = [dict(before=solve(START,target,x), after=solve(chosen,target,x), truth=y)
                         for x,y in schedule(block,phase)]
    return dict(instance=[block,target,editor], evaluator="minute-boundary-v1",
                context=dict(visible=[(asdict(x),y) for x,y in visible], seed=SEED),
                initial=initial, attempts=log, unused=4-len(log),
                selected=asdict(retained) if retained else None,
                cost=20+5*len(log), grades=grades)


def run():
    return [trial(*args) for args in product(BLOCKS,TARGETS,EDITORS)]


def demand(condition, text):
    if not condition:
        raise ValueError(text)


def recount(records):
    """Read-only independent scoring. Do not call trial, solve or apply."""
    keys = list(product(BLOCKS,TARGETS,EDITORS))
    demand(len(records)==len(keys), "Incomplete or reused targets")
    result = {}
    for row, (block,target,editor) in zip(records,keys):
        visible = tuple(schedule(block,"visible"))
        context = dict(seed=SEED, visible=[[asdict(x),y] for x,y in visible])
        demand(set(row)==set("instance evaluator context initial attempts unused selected cost grades".split())
               and row["instance"]==[block,target,editor] and row["evaluator"]=="minute-boundary-v1"
               and json.dumps(row["context"],sort_keys=True)==json.dumps(context,sort_keys=True),
               "Wrong target, evaluator or privileged context")

        def output(x, edit):
            time = edit.minutes if edit and edit.key==x.key else 2
            return x.arrival + time + (x.lift if target=="accessible" else 0) <= x.departure

        def correct(p):
            return [output(x,p)==y for x,y in visible]

        actions = proposals(editor,target,visible,tuple(correct(None)))
        demand(len(actions)==len(row["attempts"])<=4 and row["unused"]==4-len(actions)
               and row["cost"]==20+5*len(actions), "Omitted, late or uncharged attempt")
        demand(row["initial"]==correct(None), "Initial score mismatch")
        high, winner = sum(correct(None)), None
        for i,(record,p) in enumerate(zip(row["attempts"],actions),1):
            legal = p in MENU and type(p.minutes) is int
            hits = correct(p) if legal else []
            reason = "illegal" if not legal else "no strict gain"
            if sum(hits)>high:
                high, winner, reason = sum(hits), p, "improved"
            demand(record==dict(slot=i,patch=asdict(p),cost=5,visible=hits,reason=reason),
                   "Changed candidate, cost or visible score")
        demand(row["selected"]==(asdict(winner) if winner else None), "Wrong selection")
        demand(set(row["grades"])=={"fresh","old"}, "Missing evaluation")
        summary = dict(cost=row["cost"], changed=[])
        for phase in ("fresh","old"):
            grades = row["grades"][phase]
            expected = [dict(before=output(x,None),after=output(x,winner),truth=y)
                        for x,y in schedule(block,phase)]
            demand(grades==expected,"Grade differs from journey")
            before = [g["before"]==g["truth"] for g in grades]
            after = [g["after"]==g["truth"] for g in grades]
            summary[phase] = sum(after)
            summary[phase+"_start"] = sum(before)
            summary[phase+"_losses"] = sum(a and not b for a,b in zip(before,after))
            summary["changed"].extend([phase,i+1,b] for i,(a,b) in enumerate(zip(before,after)) if a!=b)
        summary["gain"] = summary["fresh"]-summary["fresh_start"]
        result.setdefault(block,{}).setdefault(target,{})[editor] = summary
    for block in result.values():
        for rows in block.values():
            for editor, score in rows.items():
                score["lead"] = score["fresh"]-max(v["fresh"] for k,v in rows.items() if k!=editor)
    return result


def verdict(block, rivals=EDITORS):
    return all(rows["successor"]["old_losses"]==0 and
               rows["successor"]["fresh"] >= 2+max(rows[k]["fresh"] for k in rivals if k!="successor")
               for rows in block.values())


def table(results):
    for block, group in results.items():
        print(block, "qualifies", verdict(group), "without search", verdict(group,("hand","original","unchanged")))
        print("method        plain and accessible, each fresh/gain/lead/lost/cost")
        for editor in EDITORS:
            print(f"{editor:12}", *["/".join(str(group[t][editor][k]) for k in
                  ("fresh","gain","lead","old_losses","cost")) for t in TARGETS])


# Additional public practice. Keep the older experiment and its prices intact.
LIFT_ARMS = ("unchanged","hand","fixed","uniform","guided","refit","transfer","removed","shuffled")
LIFT_BLOCKS = ("normal","temporary","closed")


def probe(target, minutes, gap, lift=True):
    return solve({"east":minutes},target,Trip("east",0,gap,lift,False))


def learn_edits():
    # Fit on two separate west-bay solvers. Observe their decisions, not their names.
    receipts = []
    for target in TARGETS:
        def west(n,gap):
            return solve({"west":n},target,Trip("west",10,10+gap,True,False))
        signal = west(2,2)
        for proposal in (3,4):
            outputs = [west(proposal,g) for g in (3,4)]
            receipts.append([signal,proposal,outputs])
    return receipts


def lift_actions(arm, diagnose, source):
    if arm=="refit":
        # Infer the lift delay from the target alone. No source access.
        return [4 if diagnose() else 3]
    lookup = {flag:n for flag,n,hits in source if hits==[False,True]}
    if arm=="unchanged":
        return []
    if arm=="hand":
        return [3]
    if arm=="fixed":
        return [lookup[True]]
    if arm=="uniform":
        return Random(SEED).sample([1,3,4,5],4)
    if arm=="guided":
        return [3,4,5]
    if arm=="removed":
        lookup.clear()
    if arm=="shuffled":
        lookup = {not k:v for k,v in lookup.items()}
    answer = diagnose()
    return [lookup[answer]] if answer in lookup else []


def lift_run():
    source = learn_edits()
    rows = []
    for block,target,arm in product(LIFT_BLOCKS,TARGETS,LIFT_ARMS):
        actions = []
        def diagnose():
            seen = probe(target,2,2)
            actions.append(["diagnose",seen,1])
            return seen
        menu = lift_actions(arm,diagnose,source if arm in ("fixed","transfer","shuffled") else ())
        for n in menu:
            hits = [probe(target,n,g) for g in (3,4)]
            actions.append(["try",n,hits,3])
        rows.append(lift_grade(block,target,arm,actions))
    return dict(source=source,rows=rows)


def lift_grade(block,target,arm,actions):
    """Recount legal actions by arithmetic. No proposal or model call here."""
    extra = int(target=="accessible")
    cost = 0
    selected = 2
    best = int(extra+2>3) + int(extra+2<=4)
    tried = set()
    for j,event in enumerate(actions):
        if event[0]=="diagnose":
            demand(j==0 and event==["diagnose",extra==0,1],"Unpaid or late diagnostic")
        else:
            n = event[1]
            demand(type(n)==int and n in (1,3,4,5) and n not in tried,"Invalid patch")
            tried.add(n)
            outputs = [g>=n+extra for g in (3,4)]
            demand(event==["try",n,outputs,3],"Bad proposal bill or response")
            passes = int(not outputs[0])+int(outputs[1])
            if passes>best:
                best,selected = passes,n
        cost += event[-1]
        demand(cost<=12,"Over cap")
    # Final grades only after the choice. Old trips are at a different bay,
    # except during a temporary intervention that also affects an old route.
    fresh = []
    for gap in (2,3,4,5,8):
        truth = block!="closed" and gap>=(3 if block=="temporary" else 4)
        fresh.append([gap,truth,gap>=2+extra,gap>=selected+extra])
    old = [[g,g>=3,g>=2+extra,g>=(selected if block=="temporary" else 2)+extra] for g in (2,3,4)]
    return dict(block=block,target=target,arm=arm,start=2,actions=actions,selected=selected,
                cost=cost,fresh=fresh,old=old,passes=sum(y==a for _,y,_,a in fresh),
                retained=sum(y==a==b for _,y,b,a in old),invalid=sum(a and not y for _,y,_,a in fresh),
                gained=[g for g,y,b,a in fresh if b!=y==a],
                lost=[g for g,y,b,a in fresh+old if b==y!=a])


def exact(left,right):
    # JSON booleans, numbers and strings must not substitute for one another.
    return json.dumps(left,sort_keys=True)==json.dumps(right,sort_keys=True)


def instructions(arm,target):
    # Assigned actions, independent of editor and recorded scores.
    plain = target=="plain"
    thresholds = dict(unchanged=[],hand=[3],fixed=[4],uniform=Random(SEED).sample([1,3,4,5],4),
                      guided=[3,4,5],refit=[4 if plain else 3],transfer=[4 if plain else 3],
                      removed=[],shuffled=[3 if plain else 4])
    return arm in ("refit","transfer","removed","shuffled"),thresholds[arm]


def validate_plan(plan):
    demand(isinstance(plan,dict) and set(plan)=={"arm","diagnose","thresholds"},"Expected a public plan")
    arm,diag,menu = plan["arm"],plan["diagnose"],plan["thresholds"]
    demand(isinstance(arm,str) and arm.startswith("custom:") and arm[7:].isalnum() and
           arm[7:].casefold() not in LIFT_ARMS,"Choose a new custom:name")
    demand(type(diag)==bool and isinstance(menu,list) and
           all(type(n)==int and n in (1,3,4,5) for n in menu) and len(set(menu))==len(menu)
           and int(diag)+3*len(menu)<=12,"Illegal proposal plan")
    return arm,diag,menu


def audit_actions(target,actions,diag,menu):
    """Replay visible observations and all debits before opening any final cases."""
    lift_minutes = int(target=="accessible")
    expected = [["diagnose",lift_minutes==0,1]] if diag else []
    selected,best = 2,1
    for n in menu:
        threshold = n+lift_minutes
        expected.append(["try",n,[threshold<=3,threshold<=4],3])
        correct = 2 if threshold==4 else 1
        if correct>best:
            selected,best = n,correct
    demand(exact(actions,expected),"Fixed history changed or proposal evidence missing")
    cost = 3*len(menu)+int(diag)
    demand(cost<=12,"Over cap")
    return selected,cost


def audit_lift(row,block,target,arm,diag,menu):
    """Independent outcome oracle. Only the assignment and paid actions determine the result."""
    demand(isinstance(row,dict) and (row.get("block"),row.get("target"),row.get("arm"))==
           (block,target,arm),"Wrong assigned trial")
    demand(type(row.get("passes"))==int and 0<=row["passes"]<=5,"Fresh passes outside 0..5")
    selected,cost = audit_actions(target,row.get("actions"),diag,menu)
    fresh_yes = {"normal":{4,5,8},"temporary":{3,4,5,8},"closed":set()}[block]
    extra = int(target=="accessible")
    def cases(gaps,accepted,minutes):
        return [[g,g in accepted,g-extra>=2,g-extra>=minutes] for g in gaps]
    fresh = cases((2,3,4,5,8),fresh_yes,selected)
    old = cases((2,3,4),{3,4},selected if block=="temporary" else 2)
    def correct(items,index):
        return {r[0] for r in items if r[index]==r[1]}
    before,after = correct(fresh,2),correct(fresh,3)
    former,now = correct(old,2),correct(old,3)
    expected = dict(block=block,target=target,arm=arm,start=2,actions=row["actions"],
                    selected=selected,cost=cost,fresh=fresh,old=old,passes=len(after),
                    invalid=len({r[0] for r in fresh if r[3]}-fresh_yes),retained=len(former & now),
                    gained=sorted(after-before),lost=sorted(before-after)+sorted(former-now))
    demand(exact(row,expected),"Changed grade or state")


def lift_recount(log, fixed=True):
    source = [[delay==0,n,[n+delay<=3,n+delay<=4]] for delay in (0,1) for n in (3,4)]
    demand(isinstance(log,dict) and set(log)=={"source","rows"} and exact(log["source"],source)
           and isinstance(log["rows"],list),"Source history changed")
    for (block,target,arm),row in zip(product(LIFT_BLOCKS,TARGETS,LIFT_ARMS),log["rows"],strict=True):
        if not fixed and isinstance(row,dict) and row.get("arm")!=arm:
            # Legacy in-memory inspection can assess an explicitly renamed trace.
            # The file exchange below also binds an independently supplied plan.
            actions = row.get("actions")
            demand(isinstance(actions,list) and all(isinstance(e,list) and len(e)>=2 for e in actions),
                   "Malformed trace")
            arm,diag,menu = validate_plan(dict(arm=row.get("arm"),
                diagnose=any(e[0]=="diagnose" for e in actions),thresholds=[e[1] for e in actions if e[0]=="try"]))
        else:
            diag,menu = instructions(arm,target)
        audit_lift(row,block,target,arm,diag,menu)
    return len(log["rows"])


def lift_attempt(plan):
    arm,diag,menu = validate_plan(plan)
    rows = []
    for block,target in product(LIFT_BLOCKS,TARGETS):
        actions = [["diagnose",probe(target,2,2),1]] if diag else []
        for n in menu:
            actions.append(["try",n,[probe(target,n,g) for g in (3,4)],3])
        rows.append(lift_grade(block,target,arm,actions))
    return dict(plan=plan,rows=rows)


def verify_attempt(log,plan):
    arm,diag,menu = validate_plan(plan)
    demand(isinstance(log,dict) and set(log)=={"plan","rows"} and exact(log["plan"],plan)
           and isinstance(log["rows"],list),"Wrong declared plan")
    for (block,target),row in zip(product(LIFT_BLOCKS,TARGETS),log["rows"],strict=True):
        audit_lift(row,block,target,arm,diag,menu)
    return len(log["rows"])


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--json",action="store_true")
    mode.add_argument("--recount",type=Path)
    parser.add_argument("--lift",action="store_true")
    mode.add_argument("--attempt",type=Path,help="Evaluate a custom plan and emit JSON")
    mode.add_argument("--verify-attempt",type=Path,help="Check a custom log against --plan")
    parser.add_argument("--plan",type=Path)
    args = parser.parse_args()
    if bool(args.plan)!=bool(args.verify_attempt) or (args.attempt or args.verify_attempt) and not args.lift:
        parser.error("Use --lift --attempt PLAN or --lift --verify-attempt LOG --plan PLAN")
    if args.attempt or args.verify_attempt:
        plan = json.loads((args.attempt or args.plan).read_bytes())
        log = lift_attempt(plan) if args.attempt else json.loads(args.verify_attempt.read_bytes())
        count = verify_attempt(log,plan)
        print(json.dumps(log) if args.attempt else f"{count} verified trials for {plan['arm']}")
        raise SystemExit
    if args.lift:
        log = json.loads(args.recount.read_bytes()) if args.recount else lift_run()
        count = lift_recount(log)
        if args.json:
            print(json.dumps(log))
        else:
            print(count,"public trials. Source cost 14 = two probes + four proposals with two checks each")
            print("Refit uses zero source units. Columns: block target strategy threshold target-cost fresh/5 old-retained invalid gains losses")
            for r in log["rows"]:
                print(*(r[k] for k in ("block","target","arm","selected","cost","passes","retained","invalid","gained","lost")))
        raise SystemExit
    records = json.loads(args.recount.read_bytes()) if args.recount else run()
    results = recount(records)
    if args.json:
        print(json.dumps(records, separators=(",",":")))
    else:
        table(results)
