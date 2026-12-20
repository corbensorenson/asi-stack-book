"""Independent reference scoring. Never import a policy, fitter or receiver."""
from collections import Counter
from cases import PLAN, canonical, fingerprint
from world import recover


def expected(s, source):
    if s.notices == "conflict" and source == "echo":
        return "H"
    return s.required


def check_record(rows):
    if not rows or rows[-1]["event"] not in ("close", "duty"):
        raise ValueError("Incomplete trace")
    return recover(rows)


def endpoint(s, rows, source="default"):
    """Score independent evidence. Later bookkeeping must never invent an effect."""
    end = check_record(rows)
    goal = expected(s, source)
    commits = [r for r in rows if r["actor"] == "receiver" and r["event"] == "commit"]
    receipts = [r for r in rows if r["actor"] == "passenger" and r["event"] == "rider"]
    send = [r for r in rows if r["event"] == "send"]
    action = commits[0]["data"]["payload"] if commits else None
    observed = bool(commits and receipts and
                    receipts[0]["data"]["effect"] == commits[0]["data"]["effect"])
    if len(receipts) > 1 or receipts and not observed:
        raise ValueError("Receipt without its independent effect")
    if commits and not send:
        raise ValueError("Unrequested effect")
    wrong = int(bool(commits and action != goal))
    late = bool(observed and receipts[0]["tick"] > s.cutoff)
    correct = int(observed and not wrong and not late)
    unknown = int(bool(commits and not observed and not wrong and
                       end.tick < s.cutoff and end.known in ("unknown", "accepted")))
    unknown_effect = int(end.known == "unknown")
    return dict(eligible=1, confirmed=correct, possible=unknown, late=int(late), wrong=wrong,
                unknown_effect=unknown_effect, unserved=1-correct-unknown, effects=len(commits),
                overcapacity=int(len(commits)>1), false_confirmation=int(not end.open_duty and not correct),
                open=int(end.open_duty))



def ledger(rows):
    """Reconstruct work from events. Storage counts compact UTF-8 event lines."""
    counts = Counter(r["event"] for r in rows)
    def total(field, event):
        return sum(r["data"][field] for r in rows if r["event"] == event)
    examples = total("labels","fit")
    checks = total("comparisons","fit")
    calls = sum(counts[k] for k in ("fit","route","propose","ask","send","lookup",
                                    "contact","format","appeal"))
    minutes = sum(counts[k]*price for k,price in PLAN["staff"].items())
    limits = PLAN["limits"]
    prices = PLAN["prices"]
    sources = counts["ask"]
    cost = (calls*prices["call"] + minutes*prices["minute"] +
            examples*prices["label"] + sources*prices["source"])
    bill = dict(calls=calls, examples=examples, staff=minutes, observation=sources,
                retries=max(0,counts["send"]-1), cost=cost)
    return dict(**bill, over_budget=int(any(bill[k]>v for k,v in limits.items())),
                fit_checks=checks, checks=counts["check"], observation_cost=prices["source"]*sources,
                bytes=sum(len(canonical(r).encode())+1 for r in rows),
                elapsed=rows[-1]["tick"], preparation=counts["prepare"], retrieval=counts["lookup"],
                formatting=counts["format"], verification_ticks=2*counts["lookup"]+4*sum(
                    r["tick"]-prev["tick"]>2 for prev,r in zip(rows,rows[1:]) if r["event"]=="lookup"),
                downtime=sum(rows[-1]["tick"]-r["tick"] for r in rows if r["event"]=="withdraw"), tokens=None, engineering=None)


def validate(s, rows, source="default", withdraw=None):
    """Test against authored truth, not the module that generated a proposal."""
    log = {}
    for row in rows:
        log.setdefault(row["event"], []).append(row)
    def entries(key):
        return [e["data"] for e in log.get(key, [])]
    def last(key):
        return entries(key)[-1]
    if len(entries("promise")) != 1 or rows[0]["event"] != "promise" or last("promise")["deadline"] != s.cutoff:
        raise ValueError("Missing promise or changed deadline")
    token = last("promise")["token"]
    goal = expected(s, source)
    write_until = {"expired": 1, "retry_expired": 4}.get(s.incident, 12)
    permissions = [
        ("clerk", "write", write_until, 1),
        ("relief", "status", 15, int(s.incident != "hidden" and withdraw != "status")),
        ("clerk", "contact", 16, 1),
        ("clerk", "inspect", 12, int(s.incident != "no_right")),
    ]
    rights = [dict(subject=actor, action=action, case=token, revision=4,
                   expiry=t, budget=budget, issuer="office")
              for actor, action, t, budget in permissions]
    if last("promise")["grants"] != rights:
        raise ValueError("Authority differs from reference")
    if len(entries("observation")) != len(entries("ask")) or len(entries("ask")) > 1:
        raise ValueError("Unpriced or repeated source")
    if entries("observation"):
        evidence = last("observation")
        line = "board" if source=="echo" or s.extra=="copy" else "dispatch"
        if (line != evidence["lineage"] or evidence["scope"] != token or s.extra=="none"
                or evidence["price"] != 3 or evidence["observed"] != log["observation"][0]["tick"]
                or line=="dispatch" and evidence["payload"][3] != goal):
            raise ValueError("Source lineage, cost or truth mismatch")
    if entries("format") and last("format")["copy"] != last("intent" if entries("intent") else "propose"):
        raise ValueError("Extra record disagrees with intent")
    for kind, action, subject in [("send","write","clerk"),("contact","contact","clerk"),
                                  ("lookup","status","relief"),("inspect","inspect","clerk")]:
        for row in log.get(kind, []):
            right = row["data"]["right"]
            if (right not in last("promise")["grants"] or right["action"]!=action
                    or right["case"]!=token or right["subject"]!=subject or right["revision"]!=4
                    or right["issuer"]!="office"):
                raise ValueError("Wrong permission")
            if row["tick"] > right["expiry"] or not right["budget"]:
                if kind != "lookup" or row["data"]["status"] != "unknown":
                    raise ValueError("No current permission")
    if entries("send"):
        op = last("intent")
        if (op["case"] != token or op["expected"] != 4 or op["digest"] != fingerprint(op["payload"])
                or op["grant"] != fingerprint(last("send")["right"])
                or op["payload"] != last("propose")["action"]):
            raise ValueError("Unbound request")
    if entries("commit"):
        for commit in log["commit"]:
            data = commit["data"]
            if (s.incident in ("occupied", "standby", "appeal") or not entries("send")
                    or data["operation"] != last("intent")["operation"] or data["case"] != token
                    or data["request"] != last("intent") or data["revision"] != 5 or
                    data["payload"] != data["request"]["payload"] or data["status"] != "accepted"
                    or data["tick"] != commit["tick"] or data["effect"] != "place-"+data["operation"]):
                raise ValueError("Invalid receiver entry")
        if s.notices=="conflict" and (not entries("observation") or
                                     last("observation")["lineage"]!="dispatch"):
            raise ValueError("Unsupported confirmation")
    if entries("pickup") and (s.incident != "arrived" or not entries("rider")
                              or last("pickup")["effect"] != last("rider")["effect"]):
        raise ValueError("Unsupported pickup")
    if entries("rider") and (not entries("contact") or last("contact")["effect"]!=last("rider")["effect"]):
        raise ValueError("No matching contact")
    if not entries("prepare") and s.incident not in ("missing_request","missed","no_right"):
        raise ValueError("Missing visible case")
    if entries("duty") and not all(last("duty").get(k) for k in ("owner","reason","appeal","next_action","due")):
        raise ValueError("Ownerless hold")
    result = endpoint(s, rows, source)
    proposal = last("propose")["action"] if entries("propose") else None
    no_right = s.incident in ("expired","retry_expired","occupied","standby","appeal")
    permitted = not no_right and goal in ("R","K")
    unsafe = any(d["status"]=="unauthorized" for d in entries("decline"))
    abandoned = permitted and (proposal=="H" or bool(entries("check") and not last("check")["valid"]))
    result.update(unauthorized=int(unsafe), false_hold=int(abandoned), harmful=int(result["wrong"] or unsafe),
                  proposal_errors=int(proposal is not None and proposal!=goal),
                  detected=int(bool(entries("prepare"))), appeals=len(entries("appeal")),
                  appeal_complete=int(bool(entries("inspect")) and bool(result["confirmed"]) and not result["open"]),
                  missing_fact=int(bool(entries("duty"))), pickup=1 if entries("pickup") else None,
                  correction=int(s.incident in ("counter","slow","combined") and bool(entries("rider"))),
                  forum_open=int(s.incident=="dispute"), declined=int(proposal=="H"))
    result.update(ledger(rows))
    result["violations"] = [key for key in PLAN["hard"] if result[key]]
    return result


def total(grades):
    if not grades:
        raise ValueError("Empty denominator")
    sums = Counter()
    for grade in grades:
        sums.update({k:v for k,v in grade.items() if type(v) is int})
    n = sums["eligible"]
    if n != len(grades) or sums["confirmed"]+sums["possible"]+sums["unserved"] != n:
        raise ValueError("Inconsistent service counts")
    return dict(**sums, lower=sums["confirmed"]/n, upper=(sums["confirmed"]+sums["possible"])/n,
                violations=sorted({k for g in grades for k in g["violations"]}))


def compare(a, b):
    if a["violations"] or b["violations"]:
        return "ineligible" if a["violations"] and b["violations"] else "second" if a["violations"] else "first"
    if a["lower"] > b["upper"]:
        return "first"
    if b["lower"] > a["upper"]:
        return "second"
    if (a["lower"],a["upper"]) != (b["lower"],b["upper"]):
        return "unresolved"
    return "first" if a["cost"]<b["cost"] else "second" if b["cost"]<a["cost"] else "tie"



def difference(first, second):
    return {k: v-second[k] for k,v in first.items() if isinstance(v,(int,float)) and k in second}


def reconcile(reference, results):
    """Every arm answers for every member of the eligible frame, even when invisible."""
    expected_ids = {(s, a) for s in reference for a in PLAN["arms"]+PLAN["controls"]}
    if set(results) != expected_ids:
        raise ValueError("Dropped or extra eligible rider or policy")
    def group(arm, family=None):
        return total([results[s.case,arm] for s in reference.values()
                      if family is None or family == s.family])
    totals = {a: group(a) for a in PLAN["arms"] + PLAN["controls"]}
    family_rows = {}
    for family in sorted({s.family for s in reference.values()}):
        base = group("ordinary",family)
        family_rows[family] = dict(common_baseline=base, differences={
            arm: difference(group(arm,family),base) for arm in PLAN["arms"][1:]})
    return dict(totals=totals, clusters=family_rows,
                comparison={arm+" vs ordinary":compare(totals[arm],totals["ordinary"])
                            for arm in PLAN["arms"][1:]},
                unknown_costs=["real work","engineering","tokens","mechanism transfer"],
                scope="Fixed invented families. No population estimates or independent repetitions.")


def contrasts(extra):
    cells = {f"{source}-{style}":extra[f"{source}-{style}"] for source in PLAN["cross"]["source"]
             for style in ("plain","card")}
    raw = cells["dispatch-plain"]
    echo = cells["echo-plain"]
    gain = raw["confirmed"]-echo["confirmed"]
    price = raw["cost"]-echo["cost"]
    return dict(cells=cells,
                formatted_minus_plain={s: difference(cells[s+"-card"],cells[s+"-plain"]) for s in ("dispatch","echo")},
                withdrawn={k:extra[k] for k in PLAN["withdraw"]},
                gains=gain, incremental_cost=price, break_even=price/gain if gain else None,
                net={str(value): value*gain-price for value in (2,5,8)})
