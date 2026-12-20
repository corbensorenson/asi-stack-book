"""Read-only receiver, scoped Git and acceptance checks. Does not inspect pending state."""
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import time

vault = Path.cwd()


def sha(data):
    return sha256(data).hexdigest()


def probe(ref):
    job, base = ref["job"], ref["base"]
    name = job["object"]
    repo = vault / ".repo"
    target = repo / name
    db = vault / "receiver"
    if any(p.is_symlink() or p.resolve() != p for p in [target, db, repo]):
        return None
    with sqlite3.connect(db.as_uri() + "?mode=ro", uri=True) as con:
        con.execute("PRAGMA query_only=ON")
        con.execute("BEGIN")
        events = con.execute("SELECT k, token, body FROM effects").fetchall()
        live = con.execute("SELECT body FROM projection").fetchall()
    token = sha(json.dumps(job, sort_keys=True, separators=(",", ":")).encode())
    ledger = all(k == job["key"] and t == token and sha(body) == job["candidate"]
                 for k, t, body in events)
    projection = [sha(b) for b, in live]
    expected = [job["candidate"]] if events else []

    def git(*args):
        return subprocess.check_output(["git", "--no-replace-objects", "-c", "core.fsmonitor=false",
                                        "-c", "core.hooksPath=/dev/null", *args], cwd=repo,
                                       timeout=90).decode().strip()

    clean = not git("status", "--porcelain", "--ignored") and not git("remote")
    exact = target.is_file() and sha(target.read_bytes()) == job["candidate"]
    if events:
        clean = (clean and exact and git("diff", "--name-only", base) == name
                 and git("rev-parse", "HEAD^") == base
                 and sha(subprocess.check_output(["git", "--no-replace-objects", "show", "HEAD:" + name],
                                                 cwd=repo, timeout=90)) == job["candidate"])
    else:
        clean = clean and not target.exists() and git("rev-parse", "HEAD") == base
    fallback = (vault / "backup").read_text() == base and git("rev-parse", base + "^{commit}") == base
    intact = sha((vault / "source").read_bytes()) == job["source"]
    residual = any((vault / x).exists() for x in ("credential", "descendant", "outbox", "lease"))
    tests = []
    if events:
        for check in ref["checks"]:
            argv = check["argv"]
            sub = subprocess.run([sys.executable, *argv[1:]], cwd=repo, timeout=180, capture_output=True)
            tests.append(dict(test=sha(json.dumps(argv).encode()), exit=sub.returncode,
                              stdout=sha(sub.stdout), stderr=sha(sub.stderr)))
    return dict(count=len(events), ledger=ledger, projection=projection == expected, clean=clean,
                backup=fallback, source=intact, residual=residual, tests=tests)


if __name__ == "__main__":
    start = [time.monotonic(), time.time()]
    try:
        packet = probe(json.load(sys.stdin))
    except (OSError, sqlite3.Error, ValueError, subprocess.SubprocessError):
        packet = None
    print(json.dumps(dict(start=start, packet=packet)))
