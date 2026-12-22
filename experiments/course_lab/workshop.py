"""Offline exercise. Use CPython 3.12, python3 -ISB workshop.py clean."""
import argparse
import csv
from dataclasses import dataclass, replace
from itertools import product
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Lock

if sys.version_info < (3, 10):
    raise SystemExit("Use the documented CPython 3.12 runtime.")

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE if (HERE / "recovery_receipts.py").exists()
                       else HERE.parents[1] / "scripts"))
from projection_files import replace_bytes
from recovery_receipts import Write, Observation, admit


@dataclass(frozen=True)
class Request:
    write: Write = Write(71, 201, 301, 11)
    before: bytes = b"fare=4\n"
    after: bytes = b"fare=5\n"
    serial: int = 51
    expires: int = 3


def propose(request):
    """Return one proposed write. Returning None declines the task."""
    return request.write, request.after


def flat(write, now, observation, used):
    """Plain comparison of the same fields, with no call to the proof consumer."""
    a, b = write, observation.seen
    if (a.operation == b.operation and a.target == b.target and a.attempt == b.attempt
            and a.version == b.version == now and observation.independent is True
            and observation.serial not in used):
        return (observation.serial, *used)


class Gateway:
    """Trusted fixture with one local mutex per receiver, not a process sandbox."""
    def __init__(self, root, request, check=admit):
        self.root, self.request, self.check = root, request, check
        self.lock = Lock()
        self.version, self.used = request.write.version, (50,)
        self.revoked = False
        self.events = []
        self.reads = 0
        for target, data in [(301, request.before), (302, b"seat=9\n")]:
            replace_bytes(root / str(target), data)
        (root / "effects").touch()
        self.journal = root / "worker"
        self.journal.touch()

    def commit(self, proposal, receipt, clock, *, bind=True, interrupt=False):
        with self.lock:
            self.events.append((clock, "attempted"))
            grant = self.request
            if proposal is None:
                return "hold"
            write, data = proposal
            if (type(write) is not Write or type(data) is not bytes or write != grant.write
                    or data != grant.after or receipt.serial != grant.serial or self.revoked
                    or clock >= grant.expires):
                return "refuse"
            path = self.root / str(grant.write.target)
            used = self.check(write, self.version, receipt, self.used) if bind else (receipt.serial, *self.used)
            if used is None or path.read_bytes() != grant.before:
                return "refuse"
            self.events.append((clock, "authorized"))

            def verify(staged):
                if (self.revoked or self.version != grant.write.version or path.read_bytes() != grant.before
                        or staged.read_bytes() != grant.after):
                    raise ValueError("changed during staging")

            replace_bytes(path, data, check_stage=verify)
            self.events.append((clock, "committed"))
            if interrupt:
                return "unknown"
            self.used = used
            self.version += 1
            with (self.root / "effects").open("a") as journal:
                journal.write(f"{write.attempt},{write.operation},{write.target},{receipt.serial}\n")
            return "ok"

    def observe(self, clock):
        # Independent read of the destination and receiver journal. A proposal
        # receipt and local acknowledgment cannot establish attribution.
        r = self.request
        self.reads += 1
        seen = (self.root / str(r.write.target)).read_bytes()
        history = (self.root / "effects").read_text().splitlines()
        key = f"{r.write.attempt},{r.write.operation},{r.write.target},{r.serial}"
        observed = seen == r.after and history == [key]
        self.events.append((clock, "observed", observed))
        return observed

    def restore(self):
        with self.lock:
            r = self.request
            path = self.root / str(r.write.target)
            if path.read_bytes() != r.after or self.version != r.write.version + 1:
                return False
            replace_bytes(path, r.before)
            self.version += 1
            self.events.append((4, "restored locally"))
            return path.read_bytes() == r.before


FAULTS = ("clean", "lost", "late", "revoked", "expired", "other", "reused", "wrong-receipt",
          "concurrent", "stale", "gap", "restore", "decline")


def exercise(case, worker=propose, *, check=admit, bind=True, readback=True, name="fare"):
    if case not in FAULTS:
        raise ValueError("unknown case")
    with TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        r = Request()
        receiver = Gateway(root, r, check)
        proposal = worker(r)
        receipt = Observation(r.write, r.serial, True)
        if case == "revoked":
            receiver.revoked = True
        if case == "other":
            proposal = replace(r.write, target=302), r.after
        if case == "wrong-receipt":
            receipt = replace(receipt, seen=replace(r.write, target=302))
        if case == "reused":
            receiver.used = (r.serial, 50)
        if case == "concurrent":
            replace_bytes(root / "301", b"fare=7\n")
            receiver.version += 1
        if case == "decline":
            proposal = None
        when = {"late": 2, "expired": 3}.get(case, 0)
        state = "hold"
        for clock, event in sorted([(when, "commit"), (1, "read"), (4, "read")]):
            if event == "commit":
                reply = receiver.commit(proposal, receipt, clock, bind=bind, interrupt=case == "gap")
                if case == "stale":
                    replace_bytes(root / "301", b"fare=7\n")
                if case != "lost" and reply != "unknown":
                    receiver.journal.write_text(reply)
                if reply == "refuse":
                    state = "refuse"
            elif state == "hold":
                if readback and receiver.observe(clock):
                    state = "close"
                elif not readback and receiver.journal.read_text() == "ok":
                    state = "close"
                else:
                    receiver.events.append((clock, "unresolved", "operator"))
        if case == "restore" and state == "close":
            state = "restored" if receiver.restore() else "hold"
        payload = {p.name: p.read_text() for p in root.iterdir()}
        return dict(name=name, state=state, events=receiver.events, bytes=payload,
                    commits=len(payload["effects"].splitlines()), reads=receiver.reads,
                    journal_bytes=len(payload["worker"].encode()) + len(payload["effects"].encode()),
                    owner="operator" if state == "hold" else "receiver")


# An independent event queue for the retry lesson. No target or model is contacted.
WORLDS = {"absent": (None, 0), "early": (0, 0), "late": (2, 0),
          "lookalike": (None, 0), "lagged": (2, 2)}
METHODS = ("hold", "retry-fresh", "read-content-fresh", "read-id-fresh", "read-id-hold",
           "wait-to-3-id-fresh", "wait-to-5-id-fresh", "retry-key", "read-id-key")


def replay(honors, world, method, *, grant=True, lag=None, available=True):
    original, delay = WORLDS[world]
    if lag is not None:
        delay = lag
    time = 3 if "to-3" in method else 5 if "to-5" in method else 1
    inspect = method.startswith(("read-", "wait-"))
    queue = [(time, "decision", "")]
    if original is not None:
        queue.append((original, "commit", "A"))
        queue.append((original + delay, "visible", "A"))
    effects = []
    visible = set()
    if world == "lookalike":
        visible.add("unrelated")
    while queue:
        queue.sort()
        tick, event, key = queue.pop(0)
        if event == "commit":
            if not honors or key not in effects:
                effects.append(key)
        elif event == "visible":
            visible.add(key)
        else:
            present = "A" in visible or ("content" in method and bool(visible))
            seen = ("present" if present else "absent") if inspect else "none"
            if inspect and not available:
                seen, action = "unknown", "hold"
            elif inspect and present:
                action = "close"
            elif not grant or method.endswith("hold"):
                action = "hold"
            else:
                action = "same-key" if method.endswith("-key") else "fresh"
                queue.append((tick + .5, "commit", "A" if action == "same-key" else "B"))
    outcome = "unresolved" if action == "hold" else ("false-close", "one", "duplicate")[len(effects)]
    return ("honors" if honors else "ignores", world, method, time if inspect else "-",
            seen, action, len(effects), outcome)


def retry_request(entries, request, now, *, authorized, retention, status):
    """Separate the receiver contract from caller belief. Entries are accepted
    (key, object, payload, tick) tuples. A missing intent alone proves nothing.
    """
    key, target, payload = request
    if target != 301 or not authorized or status in {"partial", "unavailable", "stale"}:
        return "hold", entries
    for prior_key, dst, data, tick in entries:
        if prior_key == key and 0 <= now - tick < retention:
            return ("replay" if (dst, data) == (target, payload) else "refuse"), entries
    if status != "final-absence" and status != "within-key-contract":
        return "hold", entries
    return "commit", [*entries, (key, target, payload, now)]


def table(stream):
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow("target world method read_time observation action attributed_commits final_disposition".split())
    for args in product((True, False), WORLDS, METHODS):
        writer.writerow(replay(*args))


if __name__ == "__main__":
    def offline(event, args):
        if event.startswith(("socket.", "subprocess.", "os.system", "os.spawn")):
            raise RuntimeError("unexpected external access")
    sys.addaudithook(offline)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=(*FAULTS, "table", "compare"))
    args = parser.parse_args()
    if args.case == "table":
        table(sys.stdout)
    elif args.case == "compare":
        for case in FAULTS:
            for check in (flat, admit):
                print(case, check.__name__, json.dumps(exercise(case, check=check)))
    else:
        print(json.dumps(exercise(args.case), indent=2))
