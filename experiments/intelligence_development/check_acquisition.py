"""Recompute booking answers by grouping notices. No model or network needed."""
from collections import Counter
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import acquisition as study


def check(value, reason):
    if not value:
        raise ValueError(reason)


def group(r, key, guarded=True):
    if key not in study.KEYS:
        return "invalid"
    if guarded and r["revised"]:
        return "H"

    def project(fields):
        return tuple(v for i,v in enumerate(fields[:3],1) if str(i) in key)

    index = {}
    for record in r["notices"]:
        index.setdefault(project(record),set()).add(record[3])
    observed = index.get(project(r["booking"]),set())
    if observed == {"N"} or observed == {"C"} and not r["flexible"]:
        return "K"
    if observed == {"C"}:
        return "R"
    return "H"


def check_answers(results):
    cases = study.tasks()
    check(len(results["rows"])==48, "missing answers")
    check({x["booking"][0] for x in cases}.isdisjoint(
        {x["booking"][0] for x in study.tasks(True)}), "shared train")
    check(Counter((x["pattern"],x["flexible"]) for x in cases) ==
          {(k,b):4 if b else 2 for k in range(1,9) for b in (True,False)}, "coverage")
    fits = results["fit"]
    for arm, fit in fits.items():
        scores = {key:sum(group(r,key)==r["gold"] for r in study.tasks(True))
                  for key in fit["scores"]}
        check(fit["scores"]==scores and fit["key"]==max(scores,key=scores.get),arm)
    keys = {arm:f["key"] for arm,f in fits.items()}
    keys.update(unguarded=keys["learned"], ordinary="12", proposal=results["proposal"])
    raw = study.lines(ROOT/"answers.jsonl")[1:]
    for r,out,response in zip(cases,results["rows"],raw):
        check(out["i"]==r["i"] and out["gold"]==r["gold"]==group(r,"12"), "booking or label")
        check(out["covered"]==(out["gold"] in {group(r,k) for k in study.MENU}),"menu")
        for arm,key in keys.items():
            check(out[arm]==group(r,key,arm!="unguarded"), arm)
        text = response["text"].strip()
        check(out["direct"]==(text if text in {"R","K","H"} else "invalid"),"parse")
    for arm in [*keys, "direct"]:
        a = results["summary"][arm]
        wins = losses = ties = invalid = total = 0
        for r in results["rows"]:
            hit = r[arm]==r["gold"]
            reference = r["learned"]==r["gold"]
            total += hit
            invalid += r[arm]=="invalid"
            if reference == hit:
                ties += 1
            elif reference:
                wins += 1
            else:
                losses += 1
        check([total,wins,losses,ties]==[a[k] for k in ("total","learned_wins","learned_losses","ties")],"paired scores")
        print(arm, "correct",total,"invalid",invalid,"learned W/L/T",wins,losses,ties,
              "by pattern",a["patterns"],"field checks",results["fields"].get(arm,0))


def main():
    sums = ROOT/"SHA256SUMS"
    if not sums.exists():
        sums = ROOT/"acquisition.sha256"
    for line in sums.read_text().splitlines():
        expected,name = line.split()
        check(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected,name)
    results = study.replay()
    check_answers(results)
    print("Without a passing specialist",results["uncovered"],"recovered",results["recovered"])
    print("Leave-one-pattern gains",results["omit_pattern"])
    for name in ("fit","answers"):
        meta,*records = study.lines(ROOT/(name+".jsonl"))
        print(name, "inputs, outputs, inference ns, load ns",
              *(sum(x[key] for x in records) for key in ("inputs","outputs","ns")),meta["load_ns"])


if __name__=="__main__":
    main()
