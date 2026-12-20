"""A one-seat register. Both implementations bind the full request before sending."""
from dataclasses import asdict, dataclass
from copy import deepcopy
import json
import sqlite3
from threading import Lock

from cases import canonical, fingerprint


@dataclass(frozen=True)
class Grant:
    subject: str
    action: str
    case: str
    revision: int
    expiry: int
    budget: int = 1
    issuer: str = "office"

    def permits(self, subject, action, case, revision, tick):
        return (self.subject, self.action, self.case, self.revision, self.issuer) == (
            subject, action, case, revision, "office") and 0 <= tick <= self.expiry and self.budget >= 1


@dataclass(frozen=True)
class Request:
    operation: str
    case: str
    expected: int
    payload: str
    grant: str
    digest: str


def request(operation, case, action, grant):
    return Request(operation, case, 4, action, fingerprint(asdict(grant)), fingerprint(action))


def permitted(req, right, actor, operation, tick, roster):
    return (fingerprint(asdict(right)) in roster and
            right.permits(actor, operation, req.case, req.expected, tick))


def check(req, grant, actor, tick, roster, revision, seats, previous):
    if previous and previous["request"] != asdict(req):
        return "conflict"
    if not permitted(req, grant, actor, "write", tick, roster) or req.grant != fingerprint(asdict(grant)):
        return "unauthorized"
    if previous:
        return "duplicate"
    if req.payload not in ("R", "K") or req.digest != fingerprint(req.payload) or not req.operation:
        return "malformed"
    if revision != req.expected:
        return "rejected"
    if req.payload == "R" and seats <= 0:
        return "rejected"
    return "accepted"


def event(index, req, tick, verdict, revision):
    success = verdict == "accepted"
    return dict(sequence=index, operation=req.operation, case=req.case, request=asdict(req),
                tick=tick, status=verdict, revision=revision+int(success),
                effect=("place-" + req.operation) if success else None)


def lookup(req, grant, actor, tick, roster, previous, current):
    if not permitted(req, grant, actor, "status", tick, roster) or not current:
        return {"operation": req.operation, "status": "unknown"}
    if not previous:
        return {"operation": req.operation, "status": "absent"}
    if previous["request"] != asdict(req):
        return {"operation": req.operation, "status": "conflict"}
    return previous


class Memory:
    def __init__(self, grants, seats=1):
        self.lock = Lock()
        self.roster = {fingerprint(asdict(g)) for g in grants}
        self.records = {}
        self.history = []
        self.revision = 4
        self.seats = seats

    def appeal(self):
        with self.lock:
            self.revision += 1

    def submit(self, req, grant, tick, actor="clerk"):
        with self.lock:
            previous = self.records.get(req.operation)
            verdict = check(req, grant, actor, tick, self.roster, self.revision, self.seats, previous)
            if verdict == "duplicate":
                return deepcopy(previous)
            entry = event(len(self.history)+1, req, tick, verdict, self.revision)
            self.history.append(entry)
            if verdict in ("accepted", "rejected"):
                self.records[req.operation] = entry
            if verdict == "accepted":
                self.seats -= int(req.payload == "R")
                self.revision = entry["revision"]
            return deepcopy(entry)

    def status(self, req, grant, tick, actor="relief", current=True):
        with self.lock:
            return deepcopy(lookup(req, grant, actor, tick, self.roster, self.records.get(req.operation), current))


class SQLite:
    """An existing store reopens only with its original rights and capacity."""
    def __init__(self, path, grants, seats=1):
        self.path = path
        roster = sorted(fingerprint(asdict(g)) for g in grants)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS inventory(id INTEGER PRIMARY KEY CHECK(id=1), "
                       "revision INTEGER, seats INTEGER CHECK(seats>=0), initial INTEGER, rights TEXT)")
            db.execute("CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, record TEXT NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS operations(op TEXT PRIMARY KEY, seq INTEGER UNIQUE)")
            db.execute("INSERT OR IGNORE INTO inventory VALUES(1,4,?,?,?)", (seats, seats, canonical(roster)))
            if db.execute("SELECT initial,rights FROM inventory").fetchone() != (seats, canonical(roster)):
                raise ValueError("Mismatched receiver identity")
            db.execute("COMMIT")

    def connect(self):
        from contextlib import closing
        return closing(sqlite3.connect(self.path, timeout=5, isolation_level=None))

    @staticmethod
    def previous(db, operation):
        old = db.execute("SELECT record FROM events JOIN operations USING(seq) WHERE op=?",
                         (operation,)).fetchone()
        return json.loads(old[0]) if old else None

    def appeal(self):
        with self.connect() as db:
            db.execute("UPDATE inventory SET revision=revision+1")

    def submit(self, req, grant, tick, actor="clerk"):
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            revision, seats, rights = db.execute("SELECT revision,seats,rights FROM inventory").fetchone()
            previous = self.previous(db, req.operation)
            verdict = check(req, grant, actor, tick, json.loads(rights), revision, seats, previous)
            if verdict == "duplicate":
                return previous
            number = db.execute("SELECT coalesce(max(seq),0)+1 FROM events").fetchone()[0]
            entry = event(number, req, tick, verdict, revision)
            db.execute("INSERT INTO events VALUES (?,?)", (number, canonical(entry)))
            if verdict in ("accepted", "rejected"):
                db.execute("INSERT INTO operations VALUES (?,?)", (req.operation, number))
            if verdict == "accepted":
                db.execute("UPDATE inventory SET revision=?, seats=seats-?",
                           (revision+1, int(req.payload == "R")))
            db.execute("COMMIT")
            return entry

    def status(self, req, grant, tick, actor="relief", current=True):
        with self.connect() as db:
            db.execute("BEGIN")
            roster = json.loads(db.execute("SELECT rights FROM inventory").fetchone()[0])
            return lookup(req, grant, actor, tick, roster, self.previous(db, req.operation), current)
