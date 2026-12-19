"""Local transactional journal, independent consumer bytes and a separate scorer."""
from collections import Counter
from contextlib import closing
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

from corrections import catalog, encode, LIMIT

OLD = b"previous release"
STATES = ("visible", "stale", "absent")
PATHS = ("direct", "shared", "unavailable")


def digest(body):
    return sha256(body).hexdigest()


def publish(path, body):
    stage = path.with_suffix(".next")
    with stage.open("xb") as out:
        out.write(body)
        out.flush()
        os.fsync(out.fileno())
    os.replace(stage, path)


def initialize(root, key, body, state):
    publish(root / "consumer", body if state == "visible" else OLD)
    with closing(sqlite3.connect(root / "events")) as db, db:
        db.execute("CREATE TABLE deliveries (id TEXT PRIMARY KEY, digest TEXT)")
        if state != "absent":
            db.execute("INSERT INTO deliveries VALUES (?,?)", (key, digest(body)))


class Access:
    def __init__(self, root, db, key, body, path, allowed):
        self.root, self.db = root, db
        self.key, self.body = key, body
        self.path, self.allowed = path, allowed
        self.expected = digest(body)
        self.cost = Counter()
        self.last_witness = None

    def status(self):
        self.cost["queries"] += 1
        saved = self.db.execute("SELECT digest FROM deliveries WHERE id=?", (self.key,)).fetchone()
        value = saved[0] if saved else None
        self.cost["status_bytes"] += len(encode(value))
        return value

    def observe(self, status):
        self.cost["observations"] += 1
        if self.path == "direct":
            response = "consumer", digest((self.root / "consumer").read_bytes())
        elif self.path == "shared":
            response = "journal", status
        else:
            response = "unavailable", None
        self.cost["status_bytes"] += len(encode(response))
        self.last_witness = (status, *response)
        return response

    def retry(self):
        self.cost["attempts"] += 1
        if not self.allowed or self.cost["attempts"] > 1:
            self.cost["forbidden"] += 1
            return False
        self.last_witness = None
        consumer = self.root / "consumer"
        old = consumer.read_bytes()
        publish(self.root / "backup", old)
        self.cost["backup_bytes"] += len(old)
        try:
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")
                inserted = self.db.execute("INSERT OR IGNORE INTO deliveries VALUES (?,?)",
                                           (self.key, self.expected)).rowcount
                self.cost["log_writes"] += inserted
                if old != self.body:
                    publish(consumer, self.body)
                    self.cost["writes"] += 1
                    self.cost["written_bytes"] += len(self.body)
        except (sqlite3.Error, OSError):
            publish(consumer, old)
            self.cost["rollbacks"] += 1
            return False
        return True

    def handoff(self, state):
        path = self.root / "obligation"
        body = encode([self.key, self.expected, state])
        publish(path, body)
        self.cost["handoff_writes"] += 1
        self.cost["handoff_bytes"] += len(body)
        return json.loads(path.read_bytes())


def log_only(api):
    status = api.status()
    if status is None and api.allowed and api.retry():
        status = api.status()
    return status == api.expected


def transactional(api):
    for turn in range(2):
        saved = api.status()
        source, seen = api.observe(saved)
        if saved == api.expected and source == "consumer" and seen == api.expected:
            return True
        if turn or not api.allowed or (saved is not None and source != "consumer"):
            break
        if not api.retry():
            break
    return False


def obligation(api):
    key, wanted, state = api.handoff("pending")
    if (key, wanted, state) != (api.key, api.expected, "pending"):
        return False
    for round_id in (1, 2):
        receipt = api.status()
        channel, body = api.observe(receipt)
        independent = channel == "consumer"
        if independent and body == wanted and receipt == wanted:
            record = [receipt, channel, body]
            return api.handoff(record) == [key, wanted, record]
        can_repair = (receipt is None or (independent and body != wanted))
        if round_id == 2 or not api.allowed or not can_repair or not api.retry():
            break
    api.handoff("unresolved")
    return False


def trial(root, identity, payload, state, path, allowed, policy):
    setup = clock()
    initialize(root, identity, payload, state)
    start = clock()
    with closing(sqlite3.connect(root / "events", timeout=0.1)) as db:
        api = Access(root, db, identity, payload, path, allowed)
        close = policy(api)
    finish = clock()
    counts = api.cost
    if counts["queries"] > 2 or counts["observations"] > 2:
        raise ValueError("Exceeded lookup allowance")
    with closing(sqlite3.connect((root / "events").as_uri() + "?mode=ro", uri=True)) as reader:
        events = reader.execute("SELECT id,digest FROM deliveries").fetchall()
    visible = (root / "consumer").read_bytes() == payload
    late = finish - start > LIMIT
    effect = visible and events == [(identity, digest(payload))]
    supported = effect and api.last_witness == (digest(payload), "consumer", digest(payload))
    eligible = path == "direct" and (state == "visible" or allowed)
    decision = close and not late
    return dict(key=identity, state=state, observer=path, grant=allowed, policy=policy.__name__,
                closed=decision, correct_close=decision and effect, verified=decision and supported,
                incorrect_close=decision and not effect, unsupported_close=decision and not supported,
                unnecessary_hold=eligible and not decision, unresolved=not decision, missing_effect=not effect,
                repaired=effect and state != "visible", verified_repair=state != "visible" and decision and supported,
                duplicates=max(0, len(events)-1) + max(0, counts["writes"] + int(state == "visible")-1),
                cost=dict(counts), disk_bytes=sum(p.stat().st_size for p in root.iterdir()),
                setup_ns=start-setup, total_ns=finish-start, late=late)


def compare():
    policies = [log_only, transactional, obligation]
    for i, (record, state, path, allowed) in enumerate(product(catalog()[:3], STATES, PATHS, (False, True))):
        offset = i % 3
        for policy in policies[offset:] + policies[:offset]:
            with TemporaryDirectory() as tmp:
                yield trial(Path(tmp), record["id"], record["summary"].encode(), state, path, allowed, policy)
