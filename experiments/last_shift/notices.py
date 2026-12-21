"""Select an approved notice. No network, model download or external effects."""
import argparse
import csv
import json
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import learn_key as lab

# The publisher issues a separate list of approved revisions and exact text.
# Neither training nor candidate selection receives the current answers.
REGISTER = {
    ("Pine","en"): (2,"Return orders within 45 days."),
    ("Pine","fr"): (2,"Retours sous 21 jours."),
    ("Cedar","en"): (1,"Returns by appointment."),
}
REQUESTS = (("Pine","web","en"),("Pine","print","fr"),("Cedar","web","en"),
            ("Cedar","web","fr"),("Pine","kiosk","en"))
# A separate acceptance fixture includes unsupported requests.
EXPECTED = [(2,"Return orders within 45 days."),(2,"Retours sous 21 jours."),
            (1,"Returns by appointment."),None,(2,"Return orders within 45 days.")]
MODES = ("ordinary","learned","shortcut","first only","unchecked","stale","withdraw","no fallback","offline")


def corpus():
    with Path(__file__).with_name("revisions.csv").open(encoding="utf8", newline="") as f:
        return [(tuple(r[:3]),int(r[3]),r[4]) for r in list(csv.reader(f))[1:]]


def prepare(dest):
    # The historical desk provides three labeled comparisons of opaque fields.
    model = lab.fit(lab.WIDE, lab.instructor("13").__getitem__, 3, "v1", task="notice")
    dest.mkdir()
    lab.save(dest/"rule.json",model)
    (dest/"cache.json").write_text(json.dumps([r for r in corpus() if r[1]==1]))


def plan(request, memory, state, mode):
    hits = []
    for fields, rev, body in memory:
        mismatch = tuple(int(x!=y) for x,y in zip(fields,request))
        if mode == "shortcut":
            keep = not (mismatch[0] or mismatch[1])
        elif state is not None:
            keep = lab.prediction(state,mismatch) is True
        else:
            keep = not (mismatch[0] or mismatch[2])
        if keep:
            hits.append((fields,rev,body))
    return sorted(hits, key=lambda row: -row[1])


def serve(request, memory, state, mode, register):
    if state is None and mode=="no fallback":
        return dict(action="hold",attempts=[],reads=0,checks=0,answer=None)
    candidates = plan(request,memory,state,mode)
    attempts = []
    checks = 0
    for fields, rev, text in candidates:
        if mode == "unchecked":
            ok = True
        else:
            checks += 1
            identity = request[0],request[2]
            ok = ((fields[0],fields[2])==identity and register.get(identity)==(rev,text))
        attempts.append(dict(source=fields,revision=rev,body=text,accepted=ok))
        if ok:
            return dict(action="return",attempts=attempts,reads=len(memory),checks=checks,answer=(rev,text))
        if mode == "first only":
            break
    return dict(action="hold",attempts=attempts,reads=len(memory),checks=checks,answer=None)


def evaluate(folder, mode):
    model = None if mode in ("ordinary","shortcut") else lab.load(folder/"rule.json", task="notice", version="v1")
    cache = json.loads((folder/"cache.json").read_text())
    updates = [] if mode=="stale" else [r for r in corpus() if r[1]>1]
    ledger = []
    for i, request in enumerate(REQUESTS):
        lost = i>=2 and mode in ("withdraw","no fallback")
        state = model["state"] if model and not lost else None
        row = serve(request,cache+updates,state,mode,{} if mode=="offline" else REGISTER)
        answer = row["answer"]
        outcome = ("right" if answer==EXPECTED[i] else "wrong") if answer else (
            "necessary hold" if EXPECTED[i] is None else "miss")
        ledger.append(dict(request=request,withdrawn=lost,outcome=outcome,**row))
    setup = model["labels"] if model else 0
    charges = dict(setup=setup, storage=len(updates), inspections=sum(r["reads"] for r in ledger),
                   proposals=0, checks=sum(r["checks"] for r in ledger))
    return dict(mode=mode,rows=ledger, service_units=charges,labels=setup,fit=model["fit_units"] if model else 0,
                units=sum(charges.values()),
                **{k:sum(r["outcome"]==k for r in ledger) for k in ("right","wrong","necessary hold","miss")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory",type=Path)
    parser.add_argument("--prepare",action="store_true")
    parser.add_argument("--json",action="store_true")
    args = parser.parse_args()
    if args.prepare:
        prepare(args.directory)
    else:
        results = [evaluate(args.directory,m) for m in MODES]
        if args.json:
            print(json.dumps(results,indent=2))
        else:
            print("mode | right wrong necessary-hold miss | units fit")
            for row in results:
                print(row["mode"],"|",row["right"],row["wrong"],row["necessary hold"],row["miss"],
                      "|",row["units"],row["fit"])
