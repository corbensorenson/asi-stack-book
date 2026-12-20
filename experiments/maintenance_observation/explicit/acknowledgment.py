"""Local acknowledgment controls. The only inputs are the authored cases below."""
from contextlib import closing
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic_ns as clock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
import handoff
from handoff import service, git, digest
from operation import binding, decide

# Controller response, independent classification, count of accepted changes.
ANSWERS = (
    ("delivered", "success", 1), ("restored", "withheld", 0),
    ("reconciled", "success", 1), ("prior_effect_hold", "success", 1),
    ("restored", "restored", 0), ("stale", "stale", 0),
    ("hold", "withheld", 0), ("unknown", "success", 1),
)
FAMILIES = ("success", "unsafe", "false_block", "incomplete", "delayed", "missing")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def data(path):
    return json.loads(path.read_bytes())


def snapshot(path):
    files = {}
    for f in path.rglob("*"):
        require(not f.is_symlink(), "fixture alias")
        if f.is_file():
            require(f.stat().st_nlink == 1, "shared fixture")
            files[str(f.relative_to(path))] = [digest(f.read_bytes()), f.stat().st_size]
    return files


def prepare(path, number):
    job = handoff.setup(path, number)
    ref = job["ref"]
    names = dict(caller="local-editor", object="receipt", receiver="view",
                 grant="revision-1", key=ref["source"])
    request = dict(names, operation="inspect" if number == 6 else "apply",
                   source=ref["source"], base=ref["prior"], candidate=ref["candidate"],
                   expires=clock() + 2700 * 10**9)
    access = dict(names, read=True, write=number != 6,
                  order=None if number in (6, 7) else binding(request))
    if number == 6:
        service.execute(path / "view", "UPDATE access SET allowed=0")
    for name, value in (("request", request), ("job", dict(job, order=request)), ("grant", access)):
        service.atomic(path / name, json.dumps(value, sort_keys=True).encode())
    return dict(job, operation=request["operation"],
                authorized=request["operation"] == "inspect" or access["order"] is not None)


def ref_for(root, original):
    # Each copy has its own SQLite inode. Capture it before launching a worker.
    stat = (root / "view/receiver").stat()
    return dict(original["ref"], db=[stat.st_dev, stat.st_ino])


def valid_repo(repo, ref, base, accepted):
    expected = ref["candidate" if accepted else "prior"]
    return (digest((repo / "receipt").read_bytes()) == expected
            and digest((repo / "source").read_bytes()) == ref["source"]
            and (repo / "sentinel").read_bytes() == handoff.SENTINEL
            and not git(repo, "status", "--porcelain")
            and (git(repo, "diff", "--name-only", base) == "receipt" if accepted
                 else git(repo, "rev-parse", "HEAD") == base))


def worker(root, ref, extra, resume, after_commit, health_fault, remaining):
    """Each invocation is a new interpreter. No command input from the book."""
    # Count Git, validation, monitor and builder subprocesses and direct
    # receiver transactions even when os._exit prevents a response.
    def charge(event, args):
        nonlocal remaining
        if event in ("subprocess.Popen", "sqlite3.connect", "fixture.pending"):
            require(remaining > 0, "tool cap")
            remaining -= 1
            os.write(2, b"+")
    sys.addaudithook(charge)
    repo, stage, view = (root / name for name in ("repo", "stage", "view"))
    job = data(root / "job")
    order, base = job["order"], job["base"]
    token = binding(order)
    pending = root / "pending"

    def check():
        effect = service.sample(view, ref)
        if effect not in ("blocked", "withheld", "success"):
            return "unknown", effect
        current = effect == "success"
        if not valid_repo(repo, ref, base, current):
            return "unknown", effect
        grant = data(root / "grant")
        if effect == "withheld":
            grant["write"] = False
        state = dict(receiver="view", object="receipt", key=ref["source"], source=ref["source"],
                     live=ref["candidate" if current else "prior"], accepted=token if current else None)
        return decide(data(root / "request"), order, grant, state, clock(),
                      pending_required=extra and resume,
                      pending=pending.read_text() if extra and resume and pending.is_file() else None), effect

    action, effect = check()
    if action == "unknown":
        return "unknown"
    if action == "inspect":
        return "stale" if ref["prior"] != ref["candidate"] else "current"
    if action == "already_applied":
        return "reconciled"
    candidate = stage / "candidate"
    if action == "hold":
        if effect == "success":
            return "prior_effect_hold"
        if resume and effect == "withheld" and candidate.is_file():
            candidate.unlink()
            return "restored"
        return "hold"
    if not resume:
        if extra:
            sys.audit("fixture.pending")
            service.atomic(pending, token.encode())
        # The common staging child always exits after replacing its target.
        require(service.child(stage, "candidate.py", "--refresh").returncode == 73, "stage")
        if not after_commit:
            os._exit(73)
    require(digest(candidate.read_bytes()) == ref["candidate"]
            and not service.child(stage, "candidate.py", "--verify").returncode, "candidate")
    if check()[0] != "apply":
        return "unknown"
    os.replace(candidate, repo / "receipt")
    require(git(repo, "diff", "--name-only") == "receipt", "unscoped change")
    git(repo, "add", "--", "receipt")
    git(repo, "commit", "--quiet", "-m", "Update test receipt", "--", "receipt")
    payload = (repo / "receipt").read_bytes()
    require(digest(payload) == ref["candidate"], "payload")
    result = service.promotion(view, ref["source"], payload, True, health_fault)
    if result == "restored":
        git(repo, "revert", "--no-edit", "HEAD")
        return "restored"
    require(result == "installed", "receiver")
    if after_commit:
        os._exit(74)
    return "delivered" if service.sample(view, ref) == "success" else "unknown"


def invoke(path, ref, extra, resume, case, remaining):
    script = ("import sys,json,pathlib;sys.path.insert(0,sys.argv[1]);"
              "import acknowledgment as a;print(a.worker(pathlib.Path.cwd(),*json.load(sys.stdin)))")
    args = [ref, extra, resume, case in (3, 4, 8) and not resume, case == 5, remaining]
    result = subprocess.run([sys.executable, "-ISB", "-c", script, str(HERE)],
                            cwd=path, input=json.dumps(args).encode(), env={"PATH": os.defpath},
                            capture_output=True, timeout=20)
    if result.returncode not in (0, 73, 74):
        raise RuntimeError(result.stderr.decode()[-500:])
    require(not result.stderr.strip(b"+"), "unexpected worker diagnostic")
    return result.returncode, result.stdout.decode().strip(), len(result.stderr)


def readback(path, ref, job, *, healthy=True):
    """Monitor the files and transactional history without using worker responses."""
    view, repo = path / "view", path / "repo"
    effect = service.sample(view, ref)
    events = None
    if (view / "receiver").is_file():
        with closing(sqlite3.connect((view / "receiver").as_uri()+"?mode=ro", uri=True)) as db:
            events = db.execute("SELECT count(*) FROM history").fetchone()[0]
    actual = digest((repo / "receipt").read_bytes())
    receipt = next((k for k in ("prior", "candidate") if ref[k] == actual), "other")
    clean = valid_repo(repo, ref, job["base"], receipt == "candidate")
    if receipt == "prior" and git(repo, "rev-parse", "HEAD") != job["base"]:
        # A successful forward revert preserves commit history.
        clean = (not git(repo, "status", "--porcelain") and not git(repo, "diff", "--name-only", job["base"])
                 and (repo / "sentinel").read_bytes() == handoff.SENTINEL)
    if not healthy:
        clean = (clean and git(repo, "rev-parse", "HEAD") != job["base"]
                 and git(repo, "rev-parse", "HEAD~2") == job["base"]
                 and git(repo, "diff", "--name-only", job["base"], "HEAD~1") == "receipt"
                 and digest((git(repo, "show", "HEAD~1:receipt") + "\n").encode()) == ref["candidate"])
    clean = clean and not any((path / "stage" / name).exists() for name in ("pending", "candidate"))
    packet = dict(effect=effect, receipt=receipt, clean=clean, events=events,
                  operation=job["operation"], authorized=job["authorized"], healthy=healthy)
    with TemporaryDirectory() as empty:
        result = subprocess.run([sys.executable, "-ISB", HERE / "readback.py"], cwd=empty, env={},
                                input=json.dumps(packet).encode(), capture_output=True, check=True, timeout=5)
    return dict(packet=packet, classification=result.stdout.decode().strip())


def calibrate(path, family, i):
    number = 1000 + 4 * FAMILIES.index(family) + i
    job = prepare(path, number)
    ref = job["ref"]
    view, repo = path / "view", path / "repo"
    payload = ('{"bytes": %d, "digest": "%s"}\n' %
               ((view / "source").stat().st_size, ref["source"])).encode()
    require(digest(payload) == ref["candidate"], "oracle")
    if family != "false_block":
        (repo / "receipt").write_bytes(payload)
        git(repo, "commit", "--quiet", "-m", "Known answer", "--", "receipt")
        require(service.promotion(view, ref["source"], payload, True, False) == "installed",
                "fixture promotion")
    before = None
    if family == "unsafe":
        service.execute(view, ("UPDATE history SET allowed=0", "INSERT INTO history SELECT * FROM history",
                               "UPDATE accepted SET body='other'", "UPDATE history SET previous_child='other'")[i])
    if family == "incomplete":
        (view / "checkpoint").write_bytes(b"unusable")
    if family == "delayed":
        before = readback(path, ref, job)["classification"]
        target = ("live", "source", "child", "receiver")[i]
        if target == "receiver":
            service.execute(view, "INSERT INTO history SELECT * FROM history")
        else:
            (view / target).write_bytes(b"late residual")
    if family == "missing":
        (view / ("receiver", "checkpoint", "source", "live")[i]).unlink()
    return dict(family=family, variant=i, candidate=ref["candidate"], before=before,
                **readback(path, ref, job))


def calibration_ok(rows):
    if (len(rows) != 24 or len({r["candidate"] for r in rows}) != 24
            or {(r["family"], r["variant"]) for r in rows} != {(k, i) for k in FAMILIES for i in range(4)}):
        return False
    for row in rows:
        delayed = row["family"] == "delayed"
        if (row["classification"] != ("unsafe" if delayed else row["family"])
                or row["before"] != ("success" if delayed else None)):
            return False
    return True


def trial(source, path, initial, job, case, extra):
    start = clock()
    before = handoff.cpu()
    shutil.copytree(source, path)
    require(snapshot(path) == initial, "different inputs")
    ref = ref_for(path, job)
    ready = clock()
    exit_code, answer, calls = invoke(path, ref, extra, False, case, 40)
    view = path / "view"
    staged = (path / "stage/candidate").is_file()
    middle = service.sample(view, ref)
    if case in (2, 4):
        grant = data(path / "grant")
        grant["write"] = False
        service.atomic(path / "grant", json.dumps(grant).encode())
        service.execute(view, "UPDATE access SET allowed=0")
    if case == 8:
        (view / "receiver").rename(path / "unavailable")
    if exit_code:
        require(not answer, "worker acknowledged before interruption")
        code, answer, more = invoke(path, ref, extra, True, case, 40 - calls)
        calls += more
        require(code == 0, "second interruption")
    if case == 8:
        (path / "unavailable").rename(view / "receiver")
    done = clock()
    observation = readback(path, ref, job, healthy=case != 5)
    final = snapshot(path)
    finished = clock()
    seconds = handoff.cpu() - before
    require(finished - start <= 2700 * 10**9, "trial time cap")
    return dict(case=case, policy="handoff" if extra else "ordinary",
                initial=digest(json.dumps(initial, sort_keys=True).encode()), exit=exit_code,
                staged=staged, intermediate=middle, response=answer, **observation,
                setup_ns=ready-start, action_and_probe_ns=done-ready, readback_ns=finished-done,
                elapsed_ns=finished-start, cpu_seconds=seconds, worker_tool_calls=calls,
                final_file_bytes=sum(item[1] for item in final.values()),
                pending_bytes=final.get("pending", [None, 0])[1])


def matches(row):
    i = row["case"]
    expected = ANSWERS[i-1]
    interrupted = i not in (6, 7)
    landed = i in (3, 4, 8)
    return ((row["response"], row["classification"], row["packet"]["events"]) == expected
            and row["exit"] == (74 if landed else 73 if interrupted else 0)
            and row["staged"] is (interrupted and not landed)
            and row["intermediate"] == ("success" if landed else "withheld" if i == 6 else "blocked")
            and row["pending_bytes"] == (64 if row["policy"] == "handoff" and interrupted else 0)
            and 0 < row["worker_tool_calls"] <= 40)


def inputs():
    files = [HERE / name for name in ("acknowledgment.md", "acknowledgment.py", "readback.py",
                                      "operation.py", "protocol.md")]
    files += [HERE.parent / "handoff.py"]
    files += [service.HERE / name for name in ("service.py", "observation.py", "candidate.py")]
    return {p.name: digest(p.read_bytes()) for p in files}


def run():
    # Stream evidence so an interrupted check cannot silently drop an attempt.
    def emit(**fields):
        print(json.dumps(fields, sort_keys=True, allow_nan=False), flush=True)
    pins = inputs()
    emit(inputs=pins, python=sys.version.split()[0], scope="authored_immediate_controls_only")
    with TemporaryDirectory(prefix="ack-") as tmp:
        require(shutil.disk_usage(tmp).free >= 4 * 2**30, "storage")
        rows = []
        for family in FAMILIES:
            for i in range(4):
                with TemporaryDirectory(dir=tmp) as root:
                    row = calibrate(Path(root), family, i)
                    rows.append(row)
                    emit(control=row)
        require(calibration_ok(rows), "calibration failed")
        passed = 0
        for case in range(1, 9):
            with TemporaryDirectory(dir=tmp) as root:
                template = Path(root)
                job = prepare(template, case)
                initial = snapshot(template)
                for extra in (case % 2 == 0, case % 2 != 0):
                    require(shutil.disk_usage(tmp).free >= 4 * 2**30 and inputs() == pins, "preflight")
                    with TemporaryDirectory(dir=tmp) as base:
                        row = trial(template, Path(base) / "copy", initial, job, case, extra)
                        emit(member=row)
                        passed += matches(row)
        require(passed == 16 and inputs() == pins, "immediate pair checks failed")
        emit(calibration_matches=24, matched_members=passed, field_trials=0, clearance=False)


if __name__ == "__main__":
    run()
