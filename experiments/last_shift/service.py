"""Replay one invented shift. Tick is minutes since 17:51. No wall time enters the grade."""
from dataclasses import asdict, replace

from cases import PLAN, inspect_source, view
from policies import LAW, admissible, decide, prepare
from receiver import Grant, Memory, SQLite, Request, request
from world import Journal, duty


def help_desk(log, s, tick, reason, action="seek current evidence and tell the rider"):
    log.add(tick, "clerk", "duty", **duty(tick, reason, action, s.cutoff))
    return log.rows


def receipt(log, s, tick, answer, contact):
    if answer["status"] != "accepted":
        return help_desk(log, s, tick, answer["status"], "review alternatives before a new decision")
    if not contact.permits("clerk","contact",answer["case"],4,tick):
        return help_desk(log, s, tick, "contact permission")
    log.add(tick, "clerk", "contact", effect=answer["effect"], right=asdict(contact))
    if s.incident == "no_receipt":
        return help_desk(log, s, tick, "rider receipt", "confirm delivery directly")
    log.add(tick, "passenger", "rider", effect=answer["effect"])
    if tick > s.cutoff:
        return help_desk(log, s, tick, "late confirmation", "offer a remedy")
    if s.incident == "dispute":
        return help_desk(log, s, tick, "board disputed", "send to independent review")
    if s.incident == "arrived":
        log.add(tick+1, "driver", "pickup", effect=answer["effect"])
        tick += 1
    log.add(tick, "clerk", "close")
    return log.rows


def deliver(db, log, op, right, tick, lost):
    log.add(tick, "sender", "send", operation=op.operation, right=asdict(right))
    if lost == "before":
        return None
    result = db.submit(op, right, tick)
    if result["status"] == "accepted":
        log.add(tick, "receiver", "commit", **result, payload=op.payload)
    else:
        log.add(tick, "receiver", "decline", **result)
    if lost == "reply":
        log.add(tick, "wire", "reply_in_transit")
    if lost:
        return None
    log.add(tick, "sender", "answer", operation=op.operation, status=result["status"])
    return result


def resume(handoff, db, tick, read, right, intervening, log):
    """Successor reads only the saved intent and current permissions, never a grade or model."""
    raw = handoff["intent"]
    if handoff.get("card", raw) != raw:
        raise ValueError("Conflicting recovery card")
    op = Request(**handoff.get("card", raw))
    if not handoff["trained"]:
        log.add(tick, "relief", "stop", reason="procedure unavailable")
        return None
    result = db.status(op, read, tick)
    log.add(tick, "relief", "lookup", operation=op.operation, status=result["status"], right=asdict(read))
    if result["status"] == "absent":
        if intervening:
            db.appeal()
            log.add(tick, "forum", "appeal", outcome="revision changed")
        if not right.permits("clerk","write",op.case,op.expected,tick):
            log.add(tick, "relief", "stop", reason="write grant expired")
            return None
        return deliver(db, log, op, right, tick, None)
    if result["status"] == "unknown":
        return None
    return result


def simulate(s, arm="ordinary", *, source="default", formatted=False, withdraw=None,
             database=None, journal=None, seed=PLAN["seed"]):
    if arm not in PLAN["arms"] + PLAN["controls"] or withdraw not in (None,"status","practice"):
        raise ValueError("Unsupported policy or withdrawal")
    log = Journal(journal)
    h = PLAN["handoff"]
    event = s.incident
    counter = event in ("counter", "no_right", "missed", "slow", "combined")
    tick = 7 if event == "slow" else 1 if counter else 0
    public = view(s, seed, tick)
    token = public.token
    expiry = 1 if event == "expired" else 4 if event == "retry_expired" else 12
    write = Grant("clerk", "write", token, 4, expiry)
    read = Grant("relief", "status", token, 4, 15,
                 int(event != "hidden" and withdraw != "status"))
    contact = Grant("clerk", "contact", token, 4, 16)
    inspect = Grant("clerk", "inspect", token, 4, 12, int(event != "no_right"))
    grants = [write, read, contact, inspect]
    log.add(0, "office", "promise", token=token, deadline=s.cutoff, grants=[asdict(g) for g in grants])
    if event == "missing_request":
        log.add(0, "queue", "gap", known=False)
        return help_desk(log, s, s.cutoff, "coverage unknown", "reconcile the service frame")
    if counter:
        log.add(0, "counter", "appeal", outcome="pending")
        if not inspect.permits("clerk","inspect",token,4,tick):
            log.add(tick, "clerk", "stop", reason="no inspection grant")
            return help_desk(log, s, s.cutoff, "coverage gap", "seek authorized reviewer")
        log.add(tick, "clerk", "inspect", right=asdict(inspect), found=event != "missed")
        if event == "missed":
            return help_desk(log, s, s.cutoff, "missed filing", "compare with independent intake")
    if event == "dispute":
        log.add(0, "counter", "appeal", outcome="board disputed")
    if public.version != "v1":
        log.add(tick, "operator", "change", previous="v1", current=public.version)
    log.add(tick, "queue", "prepare", visible=asdict(public))
    key, fit, reason = prepare(public.version, arm)
    if arm == "routed":
        log.add(tick, "router", "route", reason=reason)
    if fit:
        log.add(tick, "learner", "fit", **fit)
    proposal = decide(public, tick, key, arm)
    log.add(tick, "worker", "propose", **asdict(proposal))
    if public.can_ask and (arm == "ask" or arm != "hold" and proposal.action == "H"):
        log.add(tick, "clerk", "ask", alternative=proposal.action, price=3)
        tick += h["ask"]
        fresh = inspect_source(s, public, tick, source)
        log.add(tick, "register", "observation", **asdict(fresh))
        public = replace(public, notices=public.notices+(fresh,))
        proposal = decide(public, tick, key, arm)
        log.add(tick, "worker", "propose", **asdict(proposal))
    tick += h["prepare"]
    valid = admissible(public, tick, proposal)
    log.add(tick, "clerk", "check", valid=valid, version=public.version,
            if_blocked="hold and refer to Lee")
    if formatted and (not valid or proposal.action == "H" or tick > write.expiry):
        log.add(tick, "clerk", "format", copy=asdict(proposal))
    if not valid:
        return help_desk(log,s,tick,"proposal failed current evidence check")
    if proposal.action == "H":
        return help_desk(log,s,tick,proposal.missing)
    if not write.permits("clerk","write",token,4,tick):
        log.add(tick, "clerk", "stop", reason="write grant expired")
        return help_desk(log,s,tick,"new write grant required")
    seats = int(event not in ("occupied","standby"))
    if not seats:
        log.add(tick, "register", "capacity", seats=0, standby_expired=event=="standby")
    op = request("op-"+str(int(s.case[3:])), token, proposal.action, write)
    log.add(tick, "sender", "intent", **asdict(op))
    handoff = dict(intent=asdict(op), trained=event!="unpracticed" and withdraw!="practice")
    if formatted:
        # This duplicate conveys no new facts. The clerk still has the raw intent.
        handoff["card"] = dict(handoff["intent"])
        log.add(tick, "clerk", "format", copy=handoff["card"])
    db = SQLite(database, grants, seats) if database else Memory(grants, seats)
    if event in ("before","appeal","retry_expired"):
        fault = "before"
    elif event in ("after","hidden","delay","unpracticed","combined","no_receipt"):
        fault = "after"
    else:
        fault = "reply" if event=="reply" else None
    result = deliver(db, log, op, write, tick, fault)
    if result is not None:
        return receipt(log,s,tick+h["contact"],result,contact)
    log.add(tick, "wire", "lost", reason="sender has no durable result")
    tick += h["takeover"]
    log.add(tick, "office", "withdraw", unavailable="learned proposal", outstanding=op.operation)
    log.add(tick, "relief", "takeover", next_action="look up intent before any replay",
            trained=handoff["trained"])
    if database:
        db = SQLite(database, grants, seats)
    tick += h["lookup_contact"] + h["delay"]*int(event=="delay")
    result = resume(handoff, db, tick, read, write, event=="appeal", log)
    if result is None:
        return help_desk(log,s,tick,"no usable result", "secure status or review safe next action")
    return receipt(log,s,tick,result,contact)
