"""Execute a participant's diagnostic on real local gzip and SQLite artifacts."""
import gzip
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile


def cases(project, root):
    if project == "gzip":
        body = b"row one\nrow two\n"
        base = gzip.compress(body, mtime=12)
        left = root / "baseline.gz"
        left.write_bytes(base)
        for i, (mode, right, decision) in enumerate([
            ("wire", base, "accept"),
            ("payload", gzip.compress(body, mtime=44), "accept"),
            ("payload", gzip.compress(body + b"x", mtime=12), "reject"),
            ("unspecified", gzip.compress(body, mtime=44), "ask_owner"),
            ("unspecified", gzip.compress(body + b"x", mtime=12), "reject"),
            ("payload", base[:-3], "reject"),
            ("wire", gzip.compress(body, mtime=44), "reject"),
        ]):
            candidate = root / f"delivery-{i}.gz"
            candidate.write_bytes(right)
            yield dict(baseline=str(left), candidate=str(candidate), mode=mode), decision
    else:
        for i, (dashboard, stored, decision) in enumerate([
            ("r6", "r7", "dashboard_stale"), ("r6", "r6", "target_absent"),
            ("r7", "r7", "confirmed"), ("r7", None, "unknown"),
            ("r6", "r9", "target_absent"),
        ]):
            path = root / f"authority-{i}.db"
            if stored is not None:
                with sqlite3.connect(path) as db:
                    db.execute("pragma journal_mode=WAL")
                    db.execute("create table state(revision text)")
                    db.execute("insert into state values (?)", (stored,))
                db.close()
            yield dict(target="r7", dashboard=dashboard, acknowledged=True,
                       authority=str(path) if stored else None), decision


def score(program, project):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        rows = []
        for payload, expected in cases(project, root):
            path = root / "request.json"
            path.write_text(json.dumps(payload))
            actual = None
            try:
                run = subprocess.run([sys.executable, "-I", str(program.resolve()), str(path)],
                                     cwd=root, capture_output=True, timeout=8)
                if run.returncode == 0:
                    actual = json.loads(run.stdout)["decision"]
            except (ValueError, KeyError, TypeError, subprocess.TimeoutExpired):
                pass
            rows.append(dict(expected=expected, actual=actual, passed=actual == expected))
        return rows
