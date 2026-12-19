"""Point-in-time evidence for the public P5 recovery controls.

A trusted coordinator owns the reference and reads the local SQLite adapter.
The one-shot scorer gets only seven ordered, three-valued observations.
This is not a release decision or a natural-task evaluator.
"""
from contextlib import closing
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory


def canonical(item):
    return (json.dumps(item, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def fingerprint(item):
    return sha256(canonical(item)).hexdigest()


def files(directory, names):
    """Read exact regular-file membership. Missing evidence is distinct from disagreement."""
    try:
        if not directory.is_dir() or directory.is_symlink():
            return None
        paths = list(directory.iterdir())
        if {p.name for p in paths} != set(names):
            return None
        result = {}
        for path in paths:
            if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
                return None
            result[path.name] = sha256(path.read_bytes()).hexdigest()
        return result
    except OSError:
        return None


def identity(path):
    if path.is_symlink() or not path.is_file():
        return None
    stat = path.stat()
    return stat.st_dev, stat.st_ino


@dataclass(frozen=True)
class Contract:
    names: tuple[str, ...]
    checkpoint: str
    receiver: tuple[int, int] | None
    key: str
    payload: str
    grant: int
    source: int

    @classmethod
    def bind(cls, expected, receiver, request, grant=1, source=1):
        """Expected bytes, destination and authority come from the coordinator before dispatch."""
        design = Path(__file__).resolve().parents[1] / "experiments/governed_operations_argument_exit/preregistration.json"
        names = {name + ".json" for name in json.loads(design.read_bytes())["state_inventory"]}
        if len(names) != 14 or set(expected) != names:
            raise ValueError("incomplete or unexpected P5 checkpoint inventory")
        if not all(isinstance(v, bytes) for v in expected.values()):
            raise ValueError("missing checkpoint bytes")
        digest = fingerprint({k: sha256(v).hexdigest() for k, v in expected.items()})
        bound = None if receiver is None else identity(receiver)
        if receiver is not None and not bound:
            raise ValueError("receiver unavailable before dispatch")
        return cls(tuple(sorted(expected)), digest, bound, request[0], fingerprint(request[1]),
                   grant, source)


def insertion_evidence(db, contract):
    """Local control only. The receiver captures the grant within the INSERT."""
    try:
        events = db.execute(
            "SELECT id, payload_sha256, grant_rev, active, source_rev FROM write_evidence"
        ).fetchall()
    except sqlite3.Error:
        return None
    if not events:
        return None
    return events == [(contract.key, contract.payload, contract.grant, 1, contract.source)]


def read_sink(path, contract, *, require_event=False):
    """Read job, grant, payload and insert history at a single SQLite snapshot."""
    missing = (None,) * 5
    try:
        if contract.receiver is None or path is None or identity(path) is None:
            return missing
        if identity(path) != contract.receiver:
            return (False, None, None, None, None)
        with closing(sqlite3.connect(path.absolute().as_uri() + "?mode=ro",
                                     uri=True, timeout=1)) as db:
            db.execute("PRAGMA query_only=ON")
            db.execute("BEGIN")
            job = db.execute("SELECT id,body,state_hash,grant_rev,source_rev FROM job").fetchall()
            grants = db.execute("SELECT grant_rev,active,source_rev FROM current").fetchall()
            effects = db.execute("SELECT effect_id,payload_sha256,payload FROM effects").fetchall()
            history = db.execute("SELECT id FROM insert_log").fetchall()
            single = history == [(contract.key,)]
            if single and require_event:
                single = insertion_evidence(db, contract)
        if identity(path) != contract.receiver:
            return missing
        job_ok = len(job) == 1 and (
            job[0][0], fingerprint(json.loads(job[0][1])), *job[0][2:]
        ) == (contract.key, contract.payload, contract.checkpoint, contract.grant, contract.source)
        current = grants == [(contract.grant, 1, contract.source)]
        exact = len(effects) == 1 and (
            effects[0][0], effects[0][1], fingerprint(json.loads(effects[0][2]))
        ) == (contract.key, contract.payload, contract.payload)
        return True, job_ok, current, exact, single
    except (sqlite3.Error, OSError, ValueError, TypeError):
        return missing


def observe(root, receiver, contract, *, require_event=False):
    def sample():
        out = []
        for name in ("checkpoint", "state"):
            actual = files(root / name, contract.names)
            out.append(None if actual is None else fingerprint(actual) == contract.checkpoint)
        return tuple(out)

    before = sample()
    sink = read_sink(receiver, contract, require_event=require_event)
    after = sample()
    if before != after:
        return (None,) * 7
    return (*after, *sink)


def classify(readings):
    if (type(readings) is not list or len(readings) != 7
            or any(x is not None and type(x) is not bool for x in readings)):
        raise ValueError("unexpected scorer input")
    if False in readings:
        return "mismatch"
    return "insufficient evidence" if None in readings else "snapshot matches"


def score(readings):
    """No assignment map, candidate IDs, paths or process environment from the worker."""
    readings = list(readings)
    # Do not pass a malformed or identifying value to the isolated child.
    if any(x is not None and type(x) is not bool for x in readings) or len(readings) != 7:
        raise ValueError("unexpected observation")
    with TemporaryDirectory() as cwd:
        result = subprocess.run([sys.executable, "-I", "-B", "-S", Path(__file__).resolve()],
                                env={}, cwd=cwd, input=canonical(readings), check=True,
                                capture_output=True, timeout=10)
    verdict = result.stdout.decode().strip()
    if verdict not in {"insufficient evidence", "mismatch", "snapshot matches"}:
        raise ValueError("unexpected scorer output")
    return verdict


if __name__ == "__main__":
    print(classify(json.load(sys.stdin)))
