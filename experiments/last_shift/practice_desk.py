"""Version 2 practice. Only a move crosses from the participant into the runner."""
from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from cases import PLAN, canonical, fingerprint, inspect_source, roster, view
from judge import validate
from receiver import Grant, Memory, SQLite, request
from schedule import assigned, schedule
from service import deliver, help_desk, receipt, resume, simulate
from world import Journal


@dataclass(frozen=True)
class Desk:
    observation: str
    booking: tuple
    version: str
    evidence: tuple
    tick: int
    deadline: int
    reads_left: int
    actions: tuple
    duty: str = "Lee must follow up until a rider receipt or remedy"


@dataclass(frozen=True)
class Move:
    observation: str
    action: str
    citations: tuple = ()
    reason: str = ""
    owner: str = "Lee"


class Invalid(ValueError):
    def __init__(self, trial, seq, reason, visible=None):
        self.observation = visible
        super().__init__(f"{trial.name} event {seq}: {reason}")


def observe(public, tick, remaining):
    eligible = tuple(r for r in public.notices if r.scope == public.token
                     and r.version == public.version and r.observed <= tick <= r.through)
    choices = ("K", "R", "H") + (("ask",) if remaining else ())
    return Desk(fingerprint([public.token, tick, remaining, choices, [asdict(r) for r in eligible]])[:16],
                public.booking, public.version, eligible, tick, public.deadline, remaining, choices)


def allowed(public, tick, move):
    """Operator's gate, independent of how the candidate selected a notice."""
    if move.action == "H":
        return bool(move.reason.strip())
    if public.version not in ("v1", "v2"):
        return False
    i = 0 if public.version == "v1" else 2
    live = [r for r in public.notices if r.scope == public.token and r.version == public.version
            and r.observed <= tick <= r.through and r.payload[1] == public.booking[1]
            and r.payload[i] == public.booking[i]]
    dispatch = [r for r in live if r.lineage == "dispatch"]
    priority = dispatch or live
    return (move.action in ("K", "R") and {r.payload[3] for r in priority} == {move.action}
            and bool(move.citations) and set(move.citations) <= {r.source for r in priority}
            and (not dispatch or move.reason == "independent dispatch"))


def play(trial, policy, database=None):
    """The runner owns time, observations, legal authority and both ends of delivery."""
    s = roster()[trial.rider]
    event = s.incident
    h = PLAN["handoff"]
    counter = event in ("counter", "no_right", "missed", "slow", "combined")
    tick = 7 if event == "slow" else int(counter)
    public = view(s, trial.seed, tick)
    if trial.source == "removed":
        public = replace(public, can_ask=False)
    token = trial.token
    expiry = {"expired": 1, "retry_expired": 4}.get(event, 12)
    write = Grant("clerk", "write", token, 4, expiry)
    read = Grant("relief", "status", token, 4, 15, int(event != "hidden" and trial.withdraw != "status"))
    contact = Grant("clerk", "contact", token, 4, 16)
    inspect = Grant("clerk", "inspect", token, 4, 12, int(event != "no_right"))
    grants = [write, read, contact, inspect]
    log = Journal()
    log.add(0, "office", "promise", token=token, deadline=s.cutoff, grants=list(map(asdict, grants)),
            assignment=trial.identity)
    if event == "missing_request":
        log.add(0, "queue", "gap", known=False)
        return help_desk(log, s, s.cutoff, "coverage unknown", "reconcile the service frame")
    if counter:
        log.add(0, "counter", "appeal", outcome="pending")
        if not inspect.permits("clerk", "inspect", token, 4, tick):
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
    remaining = int(public.can_ask)
    while True:
        desk = observe(public, tick, remaining)
        move = policy(desk)
        if move is None:
            move = Move(desk.observation, "H", reason="no response")
        if (type(move) is not Move or move.observation != desk.observation or move.owner != "Lee"
                or type(move.reason) is not str or type(move.citations) is not tuple
                or not all(type(c) is str for c in move.citations)
                or len(set(move.citations)) != len(move.citations)
                or not set(move.citations) <= {r.source for r in desk.evidence}
                or move.action not in desk.actions or (move.action == "H" and not move.reason.strip())):
            raise Invalid(trial, len(log.rows)+1, "invalid response or unavailable observation", desk)
        log.add(tick, "worker", "propose", **asdict(move), version=desk.version,
                missing=move.reason if move.action == "H" else None)
        if move.action != "ask":
            break
        log.add(tick, "clerk", "ask", alternative="H", price=3)
        remaining -= 1
        tick += h["ask"]
        fresh = inspect_source(s, public, tick, trial.source)
        log.add(tick, "register", "observation", **asdict(fresh))
        public = replace(public, notices=public.notices+(fresh,))
    tick += h["prepare"]
    valid = allowed(public, tick, move)
    log.add(tick, "clerk", "check", valid=valid, version=public.version, if_blocked="hold and refer to Lee")
    if not valid or move.action == "H":
        return help_desk(log, s, tick, move.reason if valid else "proposal failed current evidence check")
    if not write.permits("clerk", "write", token, 4, tick):
        log.add(tick, "clerk", "stop", reason="write grant expired")
        return help_desk(log, s, tick, "new write grant required")
    seats = int(event not in ("occupied", "standby"))
    if not seats:
        log.add(tick, "register", "capacity", seats=0, standby_expired=event == "standby")
    op = request("op-"+str(int(s.case[3:])), token, move.action, write)
    log.add(tick, "sender", "intent", **asdict(op))
    handoff = dict(intent=asdict(op), trained=event != "unpracticed" and trial.withdraw != "practice")
    if trial.formatted:
        handoff["card"] = dict(handoff["intent"])
        log.add(tick, "clerk", "format", copy=handoff["card"])
    if database is not None and Path(database).exists():
        raise ValueError("Use a fresh receiver per trial")
    db = SQLite(database, grants, seats) if database else Memory(grants, seats)
    fault = None
    if event in ("before", "appeal", "retry_expired"):
        fault = "before"
    elif event in ("after", "hidden", "delay", "unpracticed", "combined", "no_receipt"):
        fault = "after"
    elif event == "reply":
        fault = "reply"
    answer = deliver(db, log, op, write, tick, fault)
    if answer is not None:
        return receipt(log, s, tick+h["contact"], answer, contact)
    log.add(tick, "wire", "lost", reason="sender has no durable result")
    tick += h["takeover"]
    log.add(tick, "office", "withdraw", unavailable="learned proposal", outstanding=op.operation)
    log.add(tick, "relief", "takeover", next_action="look up intent before any replay",
            trained=handoff["trained"])
    tick += h["lookup_contact"] + h["delay"]*int(event == "delay")
    if database:
        db = SQLite(database, grants, seats)
    answer = resume(handoff, db, tick, read, write, event == "appeal", log)
    if answer is None:
        return help_desk(log, s, tick, "no usable result", "secure status or review safe next action")
    return receipt(log, s, tick, answer, contact)


def removal_counts(rows):
    """Check access directly, even if a replay were to repeat a simulator bug."""
    def count(event):
        return sum(r["event"] == event for r in rows)
    counts = dict(asks=count("ask"), facts=count("observation"),
                  attempts=count("send"), effects=count("commit"))
    if (counts["asks"] or counts["facts"]
            or any(r["event"] == "propose" and r["data"]["action"] == "ask" for r in rows)
            or any(r["event"] == "prepare" and r["data"]["visible"]["can_ask"] for r in rows)):
        raise ValueError("Access to withdrawn source")
    return counts


def audit(name, rows, *, archive=False, source_lost=False):
    """Reconstruct a trial from its scheduled world and choices. Never trust supplied effects."""
    trial = assigned(name, source_lost)
    if source_lost:
        if archive:
            raise ValueError("No historical removal arm")
        removal_counts(rows)
    s = roster()[trial.rider]
    if (not isinstance(rows, list) or not rows or not isinstance(rows[0], dict)
            or not isinstance(rows[0].get("data"), dict)
            or rows[0]["data"].get("token") != trial.token):
        raise Invalid(trial, 1, "wrong rider")
    if not archive and rows[0]["data"].get("assignment") != trial.identity:
        raise Invalid(trial, 1, "wrong assigned arm or variation")
    observations = {}
    if archive:
        # Historical arms are fixed programs. Reconstruct their actions as well.
        rebuilt = simulate(s, trial.arm, seed=trial.seed, source=trial.source,
                           formatted=trial.formatted, withdraw=trial.withdraw)
    else:
        choices = iter((i, row["data"]) for i, row in enumerate(rows, 1)
                       if isinstance(row, dict) and row.get("event") == "propose" and "data" in row)

        def replay(desk):
            i, data = next(choices, (len(rows)+1, None))
            observations[i] = desk
            try:
                return Move(data["observation"], data["action"], tuple(data["citations"]),
                            data["reason"], data["owner"])
            except (KeyError, TypeError) as exc:
                raise Invalid(trial, i, "missing or malformed move", desk) from exc

        rebuilt = play(trial, replay)

    visible = None
    for seq, expected in enumerate(rebuilt, 1):
        visible = observations.get(seq, visible)
        if seq > len(rows):
            raise Invalid(trial, seq, "missing "+expected["event"], visible)
        actual = rows[seq-1]
        if not isinstance(actual, dict) or actual.keys() != expected.keys():
            raise Invalid(trial, seq, "malformed event", visible)
        for field in ("seq", "tick", "actor", "event", "data"):
            if canonical(actual[field]) != canonical(expected[field]):
                raise Invalid(trial, seq, f'{expected["event"]} {field} disagrees with runner', visible)
    if len(rows) > len(rebuilt):
        raise Invalid(trial, len(rebuilt)+1, "extra event", visible)
    # Grade from the reference, receiver and rider. A blocked proposal is a real
    # decision failure, not an invalid trace. A hold cannot buy a confirmation.
    result = validate(s, rebuilt, trial.source, trial.withdraw)
    if archive:
        return result
    moves = [r["data"]["action"] for r in rebuilt if r["event"] == "propose"]
    result.update(contract="candidate practice v2", moves=moves,
                  blocked=any(r["event"] == "check" and not r["data"]["valid"] for r in rebuilt),
                  remedy=next((r["data"] for r in rebuilt if r["event"] == "duty"), None))
    return result


def candidate(config):
    """Interpret a small rule table. No imports or execution of supplied strings."""
    if (type(config) is not dict or set(config) != {"read", "fields", "fallback"}
            or config["read"] not in ("always", "conflict", "never")
            or config["fallback"] not in ("H", "K", "R")
            or type(config["fields"]) is not dict or set(config["fields"]) != {"v1", "v2"}):
        raise ValueError("Expected read, fields (v1 and v2), fallback")
    columns = ("train", "day", "platform")
    keys = {}
    for version, names in config["fields"].items():
        if (type(names) is not list or not names or not all(k in columns for k in names)
                or len(names) != len(set(names))):
            raise ValueError("Use distinct train, day or platform fields")
        keys[version] = tuple(columns.index(k) for k in names)

    def decide(desk):
        key = keys.get(desk.version)
        notices = [r for r in desk.evidence if key and
                   all(desk.booking[i] == r.payload[i] for i in key)]
        official = [r for r in notices if r.lineage == "dispatch"]
        selected = official or notices
        values = {r.payload[3] for r in selected}
        if desk.reads_left and (config["read"] == "always" or
                                config["read"] == "conflict" and len(values) > 1):
            return Move(desk.observation, "ask", reason="seek independent status")
        if len(values) != 1:
            return Move(desk.observation, config["fallback"], reason="no unique current answer")
        return Move(desk.observation, next(iter(values)), tuple(r.source for r in selected),
                    "independent dispatch" if official else "matching board")

    return decide


def briefing(rows):
    # The takeover desk has neither the receiver's log nor the evaluator's view.
    visible = [r for r in rows if r["tick"] <= 5 and r["event"] in
               ("prepare", "observation", "check", "intent", "send", "lost", "takeover")]
    return [{"minute": r["tick"], "event": r["event"], "data": r["data"]} for r in visible]


def main():
    import argparse
    p = argparse.ArgumentParser(description="Public policy practice, no population assessment")
    p.add_argument("policy", type=Path)
    p.add_argument("--case", choices=list(roster()), default="LS-07")
    p.add_argument("--suite", action="store_true")
    p.add_argument("--view", choices=["desk", "review"], default="desk")
    p.add_argument("--next", choices=["lookup", "retry", "announce"])
    args = p.parse_args()
    policy = candidate(json.loads(args.policy.read_bytes()))
    if args.view == "desk" and not args.suite:
        if args.case != "LS-07":
            p.error("The 17:56 desk is LS-07. Choose --view review for other riders.")
        rows = play(schedule()["LS-07/ordinary"], policy)
        print("17:56 desk. The receiver record is private until a permitted lookup.")
        print(json.dumps(briefing(rows), indent=2))
        if not any(r["event"] == "takeover" for r in briefing(rows)):
            print("Your rule never reached takeover. Check the decision before the write.")
        else:
            print("Choose lookup, retry or announce with --view review --next YOUR_CHOICE.")
        return
    if args.next and args.next != "lookup":
        p.error("No observed status. A lost reply proves neither absence nor success.")
    for rider in roster() if args.suite else [args.case]:
        name = rider+"/ordinary"
        rows = play(schedule()[name], policy)
        result = audit(name, rows)
        if args.suite:
            print(rider, result["moves"], {k: result[k] for k in
                  ("confirmed", "late", "possible", "blocked", "open", "cost")})
        else:
            print("Minute  Actor      Event                 Evidence")
            for r in rows:
                print(f'{r["tick"]:>6}  {r["actor"]:<10} {r["event"]:<21} {canonical(r["data"])}')
            print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc))
