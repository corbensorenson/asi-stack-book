"""Pure event transitions and a small append-only sender journal."""
from dataclasses import asdict, dataclass, replace
import json
import os

from cases import canonical


@dataclass(frozen=True)
class State:
    tick: int = 0
    sequence: int = 0
    intent: str | None = None
    known: str = "not sent"
    receipt: bool = False
    open_duty: bool = True


def advance(state, event):
    if event["seq"] != state.sequence + 1 or event["tick"] < state.tick:
        raise ValueError("Out of order or missing event")
    state = replace(state, tick=event["tick"], sequence=event["seq"])
    what, data = event["event"], event["data"]
    if what == "intent":
        if state.intent:
            raise ValueError("Second intent")
        return replace(state, intent=data["operation"])
    if what == "send":
        if data["operation"] != state.intent or state.known not in ("not sent", "absent"):
            raise ValueError("Unsafe retry")
        return replace(state, known="unknown")
    if what in ("answer", "lookup"):
        if not state.intent or state.intent != data["operation"]:
            raise ValueError("Unbound reply")
        return replace(state, known=data["status"])
    if what == "rider":
        if state.known != "accepted":
            raise ValueError("No known acceptance")
        return replace(state, receipt=True)
    if what == "close":
        if not state.receipt:
            raise ValueError("Missing rider evidence")
        return replace(state, open_duty=False)
    return state


def recover(rows):
    state = State()
    for row in rows:
        state = advance(state, row)
    return state


class Journal:
    def __init__(self, target=None):
        self.target = target
        self.rows = []
        self.state = State()
        if target:
            target.touch(exist_ok=False)

    def add(self, clock, actor, event, **data):
        row = dict(seq=len(self.rows)+1, tick=clock, actor=actor, event=event, data=data)
        line = canonical(row)
        entry = json.loads(line)
        new = advance(self.state, entry)
        if self.target:
            with self.target.open("a") as f:
                f.write(line+"\n")
                f.flush()
                os.fsync(f.fileno())
        self.rows.append(entry)
        self.state = new


def duty(tick, missing, next_action, deadline):
    return dict(owner="Lee", next_action=next_action, due=max(deadline, tick),
                reason=missing, appeal="counter/independent-review")
