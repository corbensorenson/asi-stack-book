"""Use a learned field key after a handoff. Public interventions, no live effects."""
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from cases import canonical, fingerprint
from learn_key import fit, instructor, load, prediction
from practice_desk import Move, audit, candidate, play
from schedule import assigned, schedule
from practice_desk import removal_counts

RULE = {"v1":["train","day"], "v2":["day","platform"]}
ORDINARY = candidate(dict(fields=RULE, read="conflict", fallback="H"))


def use(model, *, ignore_version=False, source=True):
    def choose(d):
        def hold(why):
            return Move(d.observation, "H", reason=why)
        if model is None:
            return hold("no fitted rule")
        if d.version != model["version"] and not ignore_version:
            return hold("replacement evidence needed")
        selected = []
        for row in d.evidence:
            mask = tuple(int(x!=y) for x,y in zip(row.payload[:3], d.booking))
            verdict = prediction(model["state"],mask)
            if verdict is None:
                return hold("keys disagree")
            if verdict:
                selected.append(row)
        official = [r for r in selected if r.lineage == "dispatch"]
        winners = official or selected
        actions = {r.payload[-1] for r in winners}
        if len(actions)>1 and d.reads_left and source:
            return Move(d.observation, "ask", reason="resolve conflict")
        if len(actions)!=1:
            return hold("need independent current evidence")
        return Move(d.observation, actions.pop(), tuple(r.source for r in winners),
                    "independent dispatch" if official else "matching board")
    return choose


def decide(case, policy, *, source_lost=False):
    name = case+"/ordinary"
    trial = assigned(name, source_lost)
    rows = play(trial, policy)
    outcome = audit(name, rows, source_lost=source_lost)
    return dict(case=case, access=removal_counts(rows) if source_lost else None,
                trace=rows if source_lost else None, moves=outcome["moves"], first=next(
                (e["data"] for e in rows if e["event"]=="propose"), None),
                cost=outcome["cost"], staff=outcome["staff"], calls=outcome["calls"],
                checks=outcome["checks"], elapsed=outcome["elapsed"],
                effects=outcome["effects"], correct=outcome["confirmed"], late=outcome["late"],
                wrong_effect=outcome["wrong"], wrong_proposal=outcome["proposal_errors"],
                unresolved=outcome["possible"], open=outcome["open"], blocked=outcome["blocked"],
                duty=outcome["remedy"], pickup=outcome["pickup"])


def workload(initial, strategy, sequence=("LS-01", "LS-02", "LS-06", "LS-33")):
    """A notified change permits up to three new demonstrations, charged once per fit."""
    if strategy not in ("cold", "warm", "refresh", "stale", "ordinary"):
        raise ValueError("Unknown comparison")
    model = initial
    records = []
    labels = work = 0
    if strategy in ("warm","refresh","stale"):
        labels, work = model["labels"], model["fit_units"]
    for case in sequence:
        # Only announced roles have a teacher. No disclosure for LS-33.
        version = {"LS-01":"v1","LS-02":"v1","LS-06":"v2","LS-33":None}[case]
        setup = 0
        if version and (strategy=="cold" or strategy=="refresh" and model["version"]!=version):
            teacher = instructor({"v1":"12","v2":"23"}[version])
            model = fit(initial["learner"], teacher.__getitem__, 3, version)
            setup = model["labels"]
            labels += setup
            work += model["fit_units"]
        policy = ORDINARY if strategy=="ordinary" else use(model, ignore_version=strategy=="stale")
        result = decide(case, policy)
        records.append(dict(**result, policy="built-in refit" if setup else strategy, new_labels=setup, out_of_scope=version is None,
                            avoidable_hold=int(bool(version) and result["moves"][-1]=="H"),
                            knowledge="published law" if strategy=="ordinary" else "demonstrations"))
    return dict(strategy=strategy, rows=records, labels=labels, fit_units=work,
                service_cost=sum(r["cost"] for r in records), correct=sum(r["correct"] for r in records),
                priced=labels+sum(r["cost"] for r in records))


def withdrawal(model, loss="none", staff=8):
    """One old intent, then two new running-train requests on separate records."""
    if loss not in ("none","inference","artifact","source","fallback","inference+fallback"):
        raise ValueError("Unknown withdrawal")
    first = schedule()["LS-07/ordinary"]
    rows = play(first, ORDINARY)
    grade = audit(first.name, rows)
    prefix = rows[:next(i+1 for i,r in enumerate(rows) if r["event"]=="takeover")]
    # The relief clerk finishes the old operation using status. New proposals
    # start only after that confirmation. Times on new records are relative to release.
    remaining = staff-grade["staff"]
    work = []
    for case in ("LS-06","LS-10","LS-23"):
        if case == "LS-23" and remaining < 5:
            work.append(dict(case=case, disposition="refer appeal to Lee", remaining=remaining,
                             due="before the next allocation", correct=0))
            continue
        if loss == "inference+fallback":
            policy = use(None)
        elif loss in ("inference","artifact"):
            policy = ORDINARY
        elif loss == "fallback":
            policy = use(model)
        else:
            # The practiced current-law fallback can handle a changed version.
            learned = use(model)
            def policy(d):
                if d.version != model["version"]:
                    return ORDINARY(d)
                return learned(d)
        result = decide(case, policy, source_lost=loss=="source")
        uses_rule = loss in ("inference","artifact") or (
            loss in ("none","source") and model["version"] != ("v2" if case=="LS-06" else "v1"))
        result["policy"] = "ordinary" if uses_rule else "hold" if loss=="inference+fallback" else "fitted"
        remaining -= result["staff"]
        if remaining < 0:
            raise ValueError("Unfunded service")
        work.append(result)
    return dict(loss=loss, old_intent=fingerprint(prefix), old_confirmed=grade["confirmed"],
                old_effects=grade["effects"], old_receipt_tick=rows[-1]["tick"],
                old_pickup=grade["pickup"], old_cost=grade["cost"], old_staff=grade["staff"],
                rows=work, remaining=remaining)


def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("model")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    model = load(args.model)
    runs = [workload(model,k) for k in ("ordinary","cold","warm","refresh","stale")]
    shifts = [withdrawal(model,k) for k in ("none","inference","artifact","source","fallback","inference+fallback")]
    separation = decide("LS-05", use(model)) | {"policy":"fitted", "state":model["state"]}
    if args.json:
        print(canonical(dict(runs=runs, shifts=shifts, separation=separation)))
        return
    print("LS-05 fitted", separation["moves"])
    for r in runs:
        print(r["strategy"], "confirmed",r["correct"],"labels",r["labels"],"price",r["priced"],
              [(x["case"],x["moves"],x["blocked"]) for x in r["rows"]])
    for s in shifts:
        print(s["loss"], "old receipt",s["old_confirmed"],"new", [r["correct"] for r in s["rows"]],
              "staff left",s["remaining"])


if __name__=="__main__":
    main()
