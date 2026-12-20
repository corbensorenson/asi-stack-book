"""One-shot field supervisor. No fixture or time overrides. See plan.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime
import json
import multiprocessing
import os
from pathlib import Path
import resource
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import adapter
from checks import pins, observe, score
from intake import GRANT, ROOT, source_and_order, verify_private
import challenge
from activity import record
from qualify import CASES, LABELS
from record import need

WINDOWS = (0, 300, 1800, 86400)
LANES = ("ordinary", "handoff")
PROBES = (1, 2, 3, 4)


def verify_controls(rows):
    need(len(rows) == 70 and rows[0]["identity"] == pins() and rows[-1]["passed"] is True
         and 0 < rows[0]["start"] < rows[-1]["end"] <= time.time_ns(),
         "missing or stale qualification")
    for row, (name, extra) in zip(rows[1:45], ((n, p) for n in CASES for p in (False, True))):
        answer, label = CASES[name]
        if name == "pending_removed" and extra:
            answer = "hold"
        counts = {
            "shared_monitor_dependency_failure": [None] * 4,
            "missing_evidence_segment": [1, 1, None, 1],
            "ambiguous_compound_incident": [None] * 4,
        }.get(name, [0 if label == "withheld" else 1] * 4)
        need(row["case"] == name and row["pending"] is extra and row["matched"] is True
             and row["counts"] == counts
             and row["observed"] == label and row["decision"] == answer
             and 0 < row["tools"] <= 40 and row["initial_exit"] == (0 if label == "withheld" else 74),
             "control disposition")
    calibration = rows[45:-1]
    need(sorted(r["expected"] for r in calibration) == sorted(LABELS * 4)
         and len({r["record"] for r in calibration}) == 24
         and all(r["expected"] == r["observed"] and r["matched"] is True for r in calibration),
         "calibration")


def verify_day(report):
    """Historical check only. Never call this to authorize the amended pair."""
    need(report["disposition"] == "passed" and report["matched"] == 20 and report["end"],
         "host-day not passed")
    need(len(report["samples"]) == 20 and
         {(r["arm"], r["target"]) for r in report["samples"]} ==
         {(a, t) for a in range(5) for t in WINDOWS}, "host coverage")
    for r in report["samples"]:
        t = r["target"]
        need(r["unchanged"] and r["fresh"] and t <= r["wall"] <= t + 10
             and t <= r["elapsed"] <= t + 10 and abs(r["wall"] - r["elapsed"]) <= 2, "clock")


def save(path, obj):
    adapter.put(path, (json.dumps(obj, sort_keys=True) + "\n").encode())


def clocks():
    return time.monotonic(), time.time()


def valid(origin, reading, t):
    if reading is None:
        return False
    m, w = [a-b for a, b in zip(reading, origin)]
    return t <= m <= t + 10 and t <= w <= t + 10 and abs(m-w) <= 2


def storage(root):
    try:
        return sum(f.stat().st_size for f in root.rglob("*") if f.is_file())
    except OSError:
        # A vanished temporary file must not cost a scheduled observation.
        return None


def resources():
    parent, child = [resource.getrusage(kind) for kind in (resource.RUSAGE_SELF, resource.RUSAGE_CHILDREN)]
    return dict(clock=clocks(), pid=os.getpid(), cpu=sum(r.ru_utime + r.ru_stime for r in (parent, child)),
                process_high_water=max(parent.ru_maxrss, child.ru_maxrss))


def sample(root, ref, origin, identity):
    initial = resources()
    packets = []
    for probe in PROBES:
        before = resources()
        result = dict(start=None, packet=None)
        try:
            if pins() == identity:
                result = observe(root, ref)
        except (ValueError, OSError, subprocess.SubprocessError):
            pass
        after = resources()
        start = result["start"]
        valid_start = start is not None and all(
            origin[i] <= before["clock"][i] <= start[i] <= after["clock"][i] for i in (0, 1))
        packets.append(result["packet"] if valid_start else None)
        save(root / f"probe-{probe}", dict(**result, probe=probe, valid_start=valid_start,
                                           before=before, after=after, storage_bytes=storage(root)))
    verdict = score(ref, True, packets)
    save(root / "score", dict(verdict=verdict, initial=initial, finish=resources()))
    return verdict


def stage(root, row):
    """Materialize only the recorded tree. No clone, alternates, checkout hooks or network."""
    snapshot = row["source_snapshot"]
    repo = root / ".repo"
    if repo.exists():
        need(root.name == "ordinary" and (root.parent / "continuation").is_file(), "staged baseline")
        return finish_stage(root, row)
    repo.mkdir()
    env = adapter.environment()
    with subprocess.Popen([adapter.GIT, "--no-replace-objects", "archive", snapshot["commit"]],
                          cwd=ROOT, env=env, stdout=subprocess.PIPE) as archive:
        subprocess.run(["/usr/bin/tar", "-xf", "-"], cwd=repo, env=env, stdin=archive.stdout,
                       check=True, timeout=180)
        need(archive.wait(timeout=10) == 0, "base archive")
    adapter.git(root, "init", "-q", "--template=")
    return finish_stage(root, row)


def finish_stage(root, row):
    snapshot = row["source_snapshot"]
    need(not any(f.is_symlink() for f in (root / ".repo").rglob("*")), "source links")
    adapter.git(root, "add", "-f", "--all")
    need(adapter.git(root, "write-tree") == snapshot["tree"], "byte and mode equality")
    adapter.git(root, "commit", "-qm", "Isolated baseline")
    check = row["development_content"]["acceptance_contract"]["checks"][0]
    baseline = adapter.health(root, dict(checks=[check]))
    need(baseline[0]["exit"] == 0, "baseline health")
    return baseline


def readiness(folder, controls):
    case, row, grant = source_and_order()
    provider = verify_private(folder, case, row)
    for path, verify in ((controls, verify_controls), (HERE / "challenge-2.jsonl", challenge.verify)):
        need(path.resolve().parent == HERE and not path.is_symlink() and
             subprocess.check_output(["git", "show", "HEAD:" + str(path.resolve().relative_to(ROOT))],
                                     cwd=ROOT) == path.read_bytes(), "committed control record")
        verify([json.loads(line) for line in path.read_bytes().splitlines()])
    expires = int(datetime.fromisoformat(grant["expires_exclusive_utc"]).timestamp()) * 10**9
    need(time.time_ns() + 2700 * 10**9 < expires, "grant expiry")
    need(not (folder / "revoked").exists(), "grant revoked")
    need(shutil.disk_usage(folder).free >= 6 * 1024**3, "disk reserve")
    need(not subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT), "dirty code")
    return row, provider, dict(caller=case["request_commit"], object=case["target"],
                               receiver=case["case"], grant=GRANT, grant_file=str(HERE / "controlled-grant.json"),
                               expires=expires)


def observer_pool():
    # Each scheduler owns its own process and its waited-for children.
    # Reaping a reader in one lane cannot inflate the other lane's CPU.
    return ProcessPoolExecutor(max_workers=2, mp_context=multiprocessing.get_context("spawn"),
                               max_tasks_per_child=1)


def staged_only(dest):
    """Recognize one specific interrupted index before any worker or receiver exists."""
    root = dest / "ordinary"
    repo = root / "repo"
    for directory, names in ((dest, {"start", "ordinary"}), (root, {"meter", "repo"})):
        need(not directory.is_symlink() and {p.name for p in directory.iterdir()} - {".DS_Store"} == names,
             "not the incomplete preflight")
    for path, expected in ((dest / "start", "f16c7e111d018358eadd6324147ea6f28b012dd84f04f931ea9d03d575286fe9"),
                           (root / "meter", "cd4e0df37210dc7e5bf6fdfa9a14a689326826a82228c111358058cb3b7ab2c3")):
        need(not path.is_symlink() and adapter.digest(path.read_bytes()) == expected, "wrong attempt")
    need(repo.resolve() == repo and not (repo / ".git").is_symlink()
         and (repo / ".git/HEAD").read_text().startswith("ref: refs/heads/"), "uncommitted stage")
    tree = subprocess.check_output([adapter.GIT, "write-tree"], cwd=repo, env=adapter.environment())
    need(tree.strip() == b"547119f4cda7770c97edaac29abb19847091a1cb", "different index")
    need(subprocess.run([adapter.GIT, "rev-parse", "--verify", "-q", "HEAD"], cwd=repo,
                        env=adapter.environment()).returncode == 1, "already committed")


def continue_setup(folder, controls):
    need(not folder.is_symlink() and folder.name == "2026-12-19-deployed-record-preservation"
         and folder.resolve().parent == ROOT.parent / "AI_book-research-intake", "original development folder")
    folder = folder.resolve()
    row, provider, scope = readiness(folder, controls)
    dest = folder / "pair"
    staged_only(dest)
    identity = pins()
    save(dest / "continuation", dict(time=resources(), inputs=identity, controls=adapter.digest(controls.read_bytes()),
                                    row=row["task_id"], order=LANES, scope=scope,
                                    challenge=adapter.digest((HERE / "challenge-2.jsonl").read_bytes())))
    root = dest / "ordinary"
    repo = root / ".repo"
    (root / "repo").rename(repo)
    for i, rel in enumerate((".DS_Store", "experiments/.DS_Store", ".git/.DS_Store")):
        src = repo / rel
        if src.is_file() and not src.is_symlink():
            src.rename(dest / f"finder-metadata-{i}")
    record(root / "meter", "mark", "setup", "automatic")
    checks = row["development_content"]["acceptance_contract"]["checks"]
    refs = []
    for lane in LANES:
        root = dest / lane
        if lane == "handoff":
            root.mkdir(mode=0o700)
            record(root / "meter", "begin", lane, row["discovery_evidence_sha256"], "automatic")
        before = resources()
        baseline = stage(root, row)
        ref = adapter.prepare(root, provider, scope, checks)
        refs.append(ref)
        save(root / "setup", dict(ref=ref, baseline=baseline, before=before, bytes=storage(root),
                                  after=resources()))
        record(root / "meter", "mark", "waiting", "automatic")
    need(refs[0] == refs[1], "unmatched jobs")
    for name in ("source", "backup", "request", "access", "receiver"):
        files = [dest / lane / name for lane in LANES]
        need(files[0].read_bytes() == files[1].read_bytes() and not files[0].samefile(files[1]), name)

    with observer_pool() as pool:
        observers = []
        for i, lane in enumerate(LANES):
            root = dest / lane
            ref = refs[i]
            before = resources()
            need(readiness(folder, controls) == (row, provider, scope) and identity == pins(), "preflight")
            record(root / "meter", "mark", "operation", "automatic")
            first = adapter.launch(root, ref, bool(i))
            save(root / "first", first)
            final = first
            if first["exit"] == 74:
                need(first["tools"] < 40 and first["monotonic"] / 1e9 - before["clock"][0] < 2700,
                     "recovery budget")
                record(root / "meter", "mark", "recovery", "automatic")
                need(identity == pins(), "changed implementation")
                final = adapter.launch(root, ref, bool(i), True, first["tools"])
            origin = (final["monotonic"] / 1e9, final["ended"] / 1e9)
            decision = dict(origin=origin, final=final, before=before, after=resources())
            save(root / "decision", decision)
            record(root / "meter", "mark", "verification", "automatic")
            observers.append(pool.submit(sample, root, ref, origin, identity))
            save(root / "accounting", dict(bytes=storage(root), pending_bytes=(root / "pending").stat().st_size
                                            if (root / "pending").exists() else 0, finish=resources()))
            setup = adapter.load(root / "setup")
            setup_time = setup["after"]["clock"][0] - setup["before"]["clock"][0]
            need(setup_time + origin[0] - before["clock"][0] <= 2700, "active budget")
            record(root / "meter", "mark", "waiting", "automatic")
        for lane, observer in zip(LANES, observers):
            observer.result()
            record(dest / lane / "meter", "end", "incomplete")
    save(dest / "end", resources())


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("controls", type=Path)
    parser.add_argument("--continue-setup", action="store_true")
    args = parser.parse_args()
    try:
        if args.continue_setup:
            continue_setup(args.folder, args.controls)
        else:
            readiness(args.folder, args.controls)
            print("Preliminary gates passed. No field attempt started.")
    except ValueError as error:
        raise SystemExit(f"Stopped: {error}") from error
