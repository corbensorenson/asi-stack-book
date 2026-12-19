"""Two local review desks, one authoritative queue. All records are synthetic."""
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import sys

from scripts import validate_authority_effect_refinement as authority


def pack(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def assignment(number):
    # A parent permits delegation for one chapter and one operation.
    parent = authority.delegation_initial()
    child = authority.delegation_event()
    child.update(child_grant_id=101 + number, target_id=20 + number)
    parent["target_id"] = child["target_id"]
    return dict(number=number, parent=parent, child=child, alias_revision=1,
                target=child["target_id"], approval=1, active=True,
                text=f"Review chapter {20 + number}")


def initialize(path):
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE desk (id INTEGER PRIMARY KEY, current TEXT, reviewed TEXT, uses INTEGER)")
        db.execute("CREATE TABLE slips (id INTEGER PRIMARY KEY, contract TEXT, tick INTEGER)")
        db.execute("CREATE TABLE clock (tick INTEGER)")
        db.execute("INSERT INTO clock VALUES (14)")
        for i in (0, 1):
            body = pack(assignment(i))
            db.execute("INSERT INTO desk VALUES (?, ?, ?, 1)", (i, body, body))


def authorized(contract, tick):
    """The delegation and the write are separate decisions joined by the child grant."""
    parent, child = contract["parent"], contract["child"]
    ok, _, _, state, _ = authority.delegation_run([child], start=parent)
    if not ok or not contract["active"] or contract["target"] != state["target_id"]:
        return False
    initial = authority.initial() | dict(caller_ceiling=state["current_ceiling"],
                                        epoch=state["current_epoch"], time=state["logical_time"])
    binding = dict(grant_id=state["current_grant_id"], principal=state["current_delegate_id"],
                   target=state["target_id"], operation=state["operation_id"],
                   authority=state["current_ceiling"], epoch=state["current_epoch"],
                   expires=state["current_expires_at"])
    events = [authority.event(k, t) | binding for k, t in
              (("issue", 11), ("approve", 12), ("dispatch", 13), ("effect", tick))]
    return authority.run(events, start=initial)[0]


def request_review(review_store, contract):
    """Ask a separate desk for an existing judgment. A read failure leaves work pending."""
    try:
        with closing(sqlite3.connect(review_store.as_uri() + "?mode=ro", uri=True, timeout=0.05)) as db:
            approved = db.execute("SELECT approved FROM reviews WHERE assignment=?",
                                  (pack(contract),)).fetchone()
    except sqlite3.OperationalError as exc:
        if exc.sqlite_errorcode in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_CANTOPEN):
            return None
        raise
    return pack(contract) if approved == (1,) else None


def submit(db, prepared):
    """Called only while holding the writer transaction on this store."""
    number = prepared["number"]
    request = pack(prepared)
    earlier = db.execute("SELECT contract FROM slips WHERE id=?", (number,)).fetchone()
    if earlier:
        return "already recorded" if earlier[0] == request else "conflict"
    current, reviewed, uses = db.execute(
        "SELECT current, reviewed, uses FROM desk WHERE id=?", (number,)).fetchone()
    if request != current or uses != 1:
        return "changed"
    if reviewed != request:
        return "review missing"
    tick, = db.execute("SELECT tick FROM clock").fetchone()
    if not authorized(prepared, tick):
        return "ineligible"
    db.execute("INSERT INTO slips VALUES (?, ?, ?)", (number, request, tick))
    db.execute("UPDATE desk SET uses=0 WHERE id=?", (number,))
    return "recorded"


def withdraw(db, number):
    body, = db.execute("SELECT current FROM desk WHERE id=?", (number,)).fetchone()
    current = json.loads(body)
    if current["active"]:
        current["active"] = False
        current["approval"] += 1
        db.execute("UPDATE desk SET current=? WHERE id=?", (pack(current), number))
    return "withdrawn"


def decide(path, prepared, *, cancel=False, stop=None):
    """Busy and disconnected desks keep the request open. Never fall back to a read copy."""
    try:
        with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=0.05)) as db:
            with db:
                db.execute("BEGIN IMMEDIATE")
                result = withdraw(db, prepared["number"]) if cancel else submit(db, prepared)
                if stop == "uncommitted":
                    os._exit(17)
                if stop == "pause":
                    # Allow the other desk to race this writer while it owns the lock.
                    print("writing", flush=True)
                    if sys.stdin.readline() != "finish\n":
                        raise RuntimeError("coordinator did not release the writer")
            if stop == "lost_reply":
                os._exit(18)
            return result
    except sqlite3.OperationalError as exc:
        if exc.sqlite_errorcode in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_CANTOPEN):
            return "unresolved"
        raise


if __name__ == "__main__":
    database, task, action, interruption = sys.argv[1:]
    print(decide(Path(database), json.loads(task), cancel=action == "withdraw", stop=interruption))
