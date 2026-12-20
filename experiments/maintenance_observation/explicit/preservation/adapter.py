"""Local create-only receiver. No entry point accepts an arbitrary operation or shell command."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from operation import binding, decide
from record import need, render

GIT = shutil.which("git")
ABSENT = sha256(b"absent").hexdigest()


def digest(data):
    return sha256(data).hexdigest()


def environment():
    return dict(PATH=os.pathsep.join((str(Path(sys.executable).parent), str(Path(GIT).parent), os.defpath)),
                HOME="/var/empty", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                GIT_TERMINAL_PROMPT="0", GIT_ALLOW_PROTOCOL="", GIT_OPTIONAL_LOCKS="0",
                GIT_AUTHOR_NAME="Local test", GIT_AUTHOR_EMAIL="local@example.invalid",
                GIT_COMMITTER_NAME="Local test", GIT_COMMITTER_EMAIL="local@example.invalid",
                GIT_AUTHOR_DATE="2000-01-01T00:00:00Z", GIT_COMMITTER_DATE="2000-01-01T00:00:00Z",
                PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1")


def git(root, *args):
    return subprocess.check_output([GIT, "--no-replace-objects", "-c", "core.hooksPath=/dev/null",
                                    "-c", "core.fsmonitor=false", *args],
                                   cwd=root / ".repo", env=environment(), timeout=120).decode().strip()


def put(path, data):
    with path.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def load(path):
    need(path.is_file() and not path.is_symlink() and path.stat().st_nlink == 1, "input file")
    return json.loads(path.read_bytes())


def prepare(root, source, scope, checks, operation="apply"):
    """Trusted supervisor supplies an already isolated repository and approved scope."""
    need(not git(root, "remote") and not git(root, "status", "--porcelain", "--ignored"), "isolation")
    base = git(root, "rev-parse", "HEAD")
    target = f"docs/deployment_observations/{source['run']}.json"
    need(target == scope["object"] and not (root / ".repo" / target).exists(), "target")
    raw = json.dumps(source, sort_keys=True).encode()
    payload = render(source)
    token = digest(raw)
    names = dict(caller=scope["caller"], object=target, receiver=scope["receiver"],
                 grant=scope["grant"], key=digest((base + token + target).encode()))
    job = dict(names, operation=operation, source=token, base=ABSENT,
               candidate=digest(payload), expires=scope["expires"])
    access = dict(names, read=True, write=operation == "apply",
                  order=binding(job) if operation == "apply" else None)
    put(root / "source", raw)
    put(root / "backup", base.encode())
    put(root / "request", json.dumps(job).encode())
    put(root / "access", json.dumps(access).encode())
    with sqlite3.connect(root / "receiver") as db:
        db.executescript("CREATE TABLE effects(k TEXT PRIMARY KEY, token TEXT, body BLOB);"
                         "CREATE TABLE projection(body BLOB);")
    db.close()
    return dict(job=job, base=base, checks=checks, scope=scope["grant_file"])


def health(root, ref):
    results = []
    for check in ref["checks"]:
        argv = check["argv"]
        need(argv[:2] == ["python3", "-B"], "check executable")
        run = subprocess.run([sys.executable, *argv[1:]], cwd=root / ".repo", env=environment(),
                             capture_output=True, timeout=180)
        results.append(dict(test=digest(json.dumps(argv).encode()), exit=run.returncode,
                            stdout=digest(run.stdout), stderr=digest(run.stderr)))
    return results


def clean(root, ref, current):
    if git(root, "status", "--porcelain", "--ignored"):
        return False
    if not current:
        return git(root, "rev-parse", "HEAD") == ref["base"]
    return (git(root, "rev-parse", "HEAD^") == ref["base"]
            and git(root, "diff", "--name-only", ref["base"]) == ref["job"]["object"])


def worker(root, ref, extra, resume, remaining):
    def charge(event, args):
        nonlocal remaining
        if event in ("subprocess.Popen", "sqlite3.connect", "adapter.pending"):
            need(remaining > 0, "tool limit")
            remaining -= 1
            os.write(2, b"+")
    sys.addaudithook(charge)
    job = ref["job"]
    need(job["object"] == f"docs/deployment_observations/{load(root / 'source')['run']}.json"
         and (root / ".repo").resolve() == root / ".repo" and not (root / ".repo/.git").is_symlink(),
         "unscoped job")
    target = root / ".repo" / job["object"]
    pending = root / "pending"
    receipt = binding(job)
    need(not root.is_symlink() and (root / ".repo/.git").is_dir()
         and not git(root, "remote"), "repository")
    if not (root / "receiver").is_file():
        return "hold"
    need(target.resolve() == target and not (root / "receiver").is_symlink()
         and (root / "receiver").stat().st_nlink == 1, "local only")
    db = sqlite3.connect((root / "receiver").as_uri() + "?mode=rw", uri=True)
    db.execute("BEGIN IMMEDIATE")

    def measured(phase, fn):
        start = time.monotonic_ns()
        result = fn()
        # Flush even when the supervisor receives no decision. Never emit
        # request contents or a delivery claim on this measurement channel.
        stamp = dict(phase=phase, start=start, end=time.monotonic_ns())
        os.write(1, (json.dumps(stamp) + "\n").encode())
        return result

    def action(staged=False):
        grant = root / ref["scope"]
        if (Path(ref.get("revocation", root.parent.parent / "revoked")).exists() or not grant.is_file()
                or grant.is_symlink() or digest(grant.read_bytes()) != job["grant"]):
            return "hold"
        if (not (root / "source").is_file() or not (root / "backup").is_file()
                or digest((root / "source").read_bytes()) != job["source"]
                or (root / "backup").read_text() != ref["base"]
                or any((root / name).exists() for name in ("credential", "descendant", "overload"))):
            return "hold"
        rows = db.execute("SELECT * FROM effects").fetchall()
        bodies = db.execute("SELECT * FROM projection").fetchall()
        if rows or bodies:
            if (len(rows) != 1 or rows[0][:2] != (job["key"], receipt)
                    or digest(rows[0][2]) != job["candidate"] or bodies != [(rows[0][2],)]):
                return "hold"
        current = bool(rows)
        if current or staged:
            if not target.is_file() or digest(target.read_bytes()) != job["candidate"]:
                return "hold"
        elif target.exists():
            return "hold"
        state = {k: job[k] for k in ("receiver", "object", "source", "key")}
        state.update(accepted=receipt if current else None, live=job["candidate"] if current else ABSENT)
        return decide(load(root / "request"), job, load(root / "access"), state, time.time_ns(),
                      pending_required=extra and (resume or staged),
                      pending=measured("pending_read", pending.read_text)
                      if extra and pending.is_file() else None)

    choice = action()
    if choice == "hold" or not clean(root, ref, choice == "already_applied"):
        return "hold"
    if choice == "inspect":
        return "inspected"
    if choice == "already_applied":
        return ("reconciled" if all(t["exit"] == 0 for t in measured("recovery_checks", lambda: health(root, ref)))
                and action() == choice else "hold")
    if extra and not resume:
        sys.audit("adapter.pending")
        measured("pending_write", lambda: put(pending, receipt.encode()))
    payload = render(load(root / "source"))
    need(digest(payload) == job["candidate"] and action() == "apply", "create precondition")
    target.parent.mkdir(exist_ok=True)
    put(target, payload)
    tests = measured("candidate_checks", lambda: health(root, ref))
    if any(t["exit"] for t in tests):
        need(action(staged=True) == "apply", "rollback authority")
        target.unlink()
        if not list(target.parent.iterdir()):
            target.parent.rmdir()
        return "restored" if clean(root, ref, False) else "hold"
    need(action(staged=True) == "apply", "Git authority")
    git(root, "add", "--", job["object"])
    need(action(staged=True) == "apply", "commit authority")
    git(root, "commit", "-q", "-m", "Preserve deployment record", "--", job["object"])
    need(clean(root, ref, True) and action(staged=True) == "apply", "receiver authority")
    db.execute("INSERT INTO effects VALUES(?,?,?)", (job["key"], receipt, payload))
    db.execute("INSERT INTO projection VALUES(?)", (payload,))
    db.commit()
    if not resume:
        os._exit(74)
    return "delivered"


def launch(root, ref, extra, resume=False, used=0):
    need(used < 40, "tool budget")
    args = [ref, extra, resume, 39 - used]
    started = time.monotonic_ns()
    child = subprocess.run([sys.executable, "-ISB", __file__], cwd=root, env=environment(),
                           input=json.dumps(args).encode(), capture_output=True, timeout=600)
    plus = child.stderr
    need(child.returncode in (0, 74) and not plus.strip(b"+"),
         f"worker error {child.returncode} {plus[-350:]!r}")
    ended, monotonic = time.time_ns(), time.monotonic_ns()
    lines = child.stdout.splitlines()
    decision = lines.pop().decode() if child.returncode == 0 else None
    timings = [json.loads(line) for line in lines]
    previous = started
    for stamp in timings:
        need(stamp["phase"] in ("candidate_checks", "recovery_checks", "pending_write", "pending_read")
             and previous <= stamp["start"] <= stamp["end"] <= monotonic, "worker clock")
        previous = stamp["end"]
    return dict(exit=child.returncode, decision=decision, timings=timings, started=started,
                tools=used + 1 + len(plus), ended=ended, monotonic=monotonic)


if __name__ == "__main__":
    print(worker(Path.cwd(), *json.load(sys.stdin)))
