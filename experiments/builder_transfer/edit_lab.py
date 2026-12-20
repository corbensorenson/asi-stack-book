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


def recount(records):
    """Read-only independent scoring. Do not call trial, solve or apply."""
    def demand(condition, text):
        if not condition:
            raise ValueError(text)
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


if __name__=="__main__":
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--json",action="store_true")
    mode.add_argument("--recount",type=Path)
    args = parser.parse_args()
    records = json.loads(args.recount.read_bytes()) if args.recount else run()
    results = recount(records)
    if args.json:
        print(json.dumps(records, separators=(",",":")))
    else:
        table(results)
