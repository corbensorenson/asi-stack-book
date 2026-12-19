"""Opt-in five-minute local observation control. No model, admission or campaign output."""
from contextlib import closing
from dataclasses import asdict
from datetime import datetime, timezone
import json
from pathlib import Path
import secrets
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
import p5_recovery_observer as observer


def read_only():
    """Receive only anonymous local directories and pre-dispatch reference values."""
    samples = []
    for name, data in json.load(sys.stdin):
        root = Path(name)
        data["receiver"] = tuple(data["receiver"])
        readings = observer.observe(root, root / "receiver.sqlite", observer.Contract(**data))
        samples.append(list(readings))
    print(json.dumps(samples))


def setup(root, state, adapter):
    for part in ("checkpoint", "state"):
        (root / part).mkdir(parents=True)
        for name, value in state.items():
            (root / part / name).write_bytes(value)
    request = ("request-001", {"prediction": 0.475})
    db = root / "receiver.sqlite"
    adapter.prepare(db, request, state)
    with closing(sqlite3.connect(db)) as conn:
        conn.executescript("""
            CREATE TABLE insert_log(id TEXT);
            CREATE TRIGGER count_inserts AFTER INSERT ON effects
            BEGIN INSERT INTO insert_log VALUES(new.effect_id); END;
        """)
    bound = observer.Contract.bind(state, db, request)
    if adapter.dispatch(db, request, adapter.snapshot(state)) != "recorded":
        raise RuntimeError("ordinary receiver refused setup")
    return str(root), asdict(bound)


def change(roots, state, second):
    def projection(case, restore=False):
        name = "derived_artifacts.json"
        (roots[case] / "state" / name).write_bytes(state[name] if restore else b'{"stale":true}\n')

    receiver = roots["gap"] / "receiver.sqlite"
    hidden = receiver.with_suffix(".offline")
    if second == 15:
        projection("persistent")
        projection("restored")
        receiver.rename(hidden)
        with closing(sqlite3.connect(roots["repeat"] / "receiver.sqlite")) as db, db:
            db.execute("INSERT OR REPLACE INTO effects SELECT * FROM effects")
    elif second == 45:
        projection("restored", restore=True)
        hidden.rename(receiver)
    elif second in (75, 78):
        projection("brief", restore=second == 78)
    else:
        raise ValueError(second)


def monitor(packet, cwd):
    result = subprocess.run([sys.executable, "-I", "-B", "-S", HERE, "--read"],
                            cwd=cwd, env={}, input=observer.canonical(packet),
                            capture_output=True, check=True, timeout=5)
    readings = json.loads(result.stdout)
    if len(readings) != len(packet):
        raise ValueError("incomplete monitor output")
    return [observer.classify(row) for row in readings]


def experiment(base):
    sys.path.insert(0, str(HERE.parent))
    from test_p5_qualification_boundary import prior_state, adapter
    state = prior_state()
    cases = ["ordinary", "persistent", "restored", "gap", "repeat", "brief"]
    secrets.SystemRandom().shuffle(cases)
    roots = {case: base / secrets.token_hex(10) for case in cases}
    packet = [setup(roots[case], state, adapter) for case in cases]
    print("Start UTC", datetime.now(timezone.utc).isoformat(), flush=True)
    t0 = time.monotonic()
    invalid = []
    for second in sorted([*range(0, 301, 30), 15, 45, 75, 78]):
        time.sleep(max(0, t0 + second - time.monotonic()))
        begin = time.monotonic() - t0
        if second % 30:
            change(roots, state, second)
            outcome = "intervention"
        else:
            try:
                outcome = dict(zip(cases, monitor(packet, base), strict=True))
            except (subprocess.SubprocessError, OSError, ValueError, TypeError):
                outcome = "missing observation"
                invalid.append(second)
        end = time.monotonic() - t0
        if begin < second or end > second + 5:
            invalid.append(second)
            outcome = "invalid timing"
        print(second, round(begin, 4), round(end, 4), outcome, flush=True)
    print("Retained until cleanup (bytes)", sum(p.stat().st_size for p in base.rglob("*") if p.is_file()))
    if invalid:
        raise RuntimeError(f"unusable windows or interventions: {invalid}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--read"]:
        read_only()
    elif sys.argv[1:] == ["--five-minutes"]:
        with TemporaryDirectory(prefix="p5-elapsed-") as temp:
            experiment(Path(temp).resolve())
    else:
        raise SystemExit("Use --five-minutes for one disposable local run.")
