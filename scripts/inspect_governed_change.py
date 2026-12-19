#!/usr/bin/env python3
"""Replay the locked P5-U1 example, then read its files and local Git refs back."""

from __future__ import annotations

import argparse
from collections import defaultdict
from contextlib import nullcontext
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Timer
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
DESIGN = ROOT / "experiments/p5_u1_governed_repository_change/design.json"
OWNER = "scripts/build_human_reader_current.py"
COPY = "editions/reader_manuscript/current/_quarto.yml"
FILES = (OWNER, COPY)
FIX = b'  repo-subdir: "editions/reader_manuscript/current"'
GOVERNED = "full_governed"
OUTCOMES = {
    "happy": "useful_change_complete",
    "blocked_authority": "blocked_before_effect",
    "crash_recovery": "recovered_and_completed",
    "external_effect_compensation": "external_effect_compensated_history_retained",
}


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def load(path):
    return json.loads(path.read_bytes())


def git(directory, *args):
    return subprocess.run(
        ["git", *args], cwd=directory, capture_output=True, check=True, timeout=15,
    ).stdout


def archive_inputs(root, *, collect=None):
    # Anchor the existing Evidence Registry kit, including its two file names.
    design = root / DESIGN.relative_to(ROOT)
    lock = design.parent / "standalone_inputs/input_lock.json"

    def checksum(data):
        return sha256(data).hexdigest()

    lock_bytes = lock.read_bytes()
    check(checksum(lock_bytes) == "f9b9711a2680d0ee0bedf267e899adc818f26fd3378e568208fd61cf6e8ed63f",
          "archive input lock")
    manifest = json.loads(lock_bytes)
    raw = design.read_bytes()
    check(checksum(raw) == "6c2d52bc41c3878b80f3dc2c91ee6307f4076a2b92e9206ce7b55134ee12ee4a",
          "archive design")
    plan = json.loads(raw)
    runner = "scripts/run_p5_u1_governed_repository_change.py"
    engine = (root / runner).read_bytes()
    check(checksum(engine) == manifest["runners"][runner], "archive runner")
    check(plan["task"]["pre_fix_commit"] == manifest["origin_commit"]
          and set(manifest["files"]) == set(FILES), "archive identity")
    blobs = {}
    for name, entry in manifest["files"].items():
        blobs[name] = (root / entry["path"]).read_bytes()
        check(checksum(blobs[name]) == entry["sha256"], f"archive bytes for {name}")
    if collect is not None:
        collect.update({lock.relative_to(root).as_posix(): lock_bytes,
                        design.relative_to(root).as_posix(): raw, runner: engine})
        collect.update({row["path"]: blobs[name] for name, row in manifest["files"].items()})
    return plan, blobs


def archive_trials(workspace, runner, plan, blobs):
    # Only reuse the locked trial engine. The full result includes Git history
    # and current checkout assertions that cannot be made from an archive.
    from unittest.mock import patch

    base = plan["task"]["pre_fix_commit"]

    def read(commit, name):
        check(commit == base and name in FILES, "unrecognized archived input")
        return blobs[name]

    workspace.mkdir()
    with patch.object(runner, "old_bytes", read):
        trials = [runner.run_trial(workspace, plan, route, path)
                  for route in plan["routes"] for path in plan["paths"]]
    return {"task": {"pre_fix_commit": base, "outcome_known_before_route_replay": True},
            "trials": trials, "support_state_effect": "none", "release_effect": "none"}


def replay(workspace, archived=False):
    """Observe calls without editing the frozen runner or its result schema."""
    inputs = archive_inputs(ROOT) if archived else None
    sys.path.insert(0, str(ROOT / "scripts"))
    import run_p5_u1_governed_repository_change as runner

    observations = defaultdict(list)
    attempts = defaultdict(list)
    edit = runner.mutate_and_reject.__code__
    test = runner.ordinary_test.__code__

    def collect(frame, event, value):
        if frame.f_code is runner.insert_fix.__code__ and event in ("call", "return"):
            target = frame.f_locals["path"]
            trial = target.relative_to(workspace).parts[0]
            relative = target.relative_to(workspace / trial / "work").as_posix()
            if event == "call":
                attempts[trial].append(relative)
            if trial.startswith(GOVERNED + "--"):
                # The parent reads both files while the trial is stopped. Send no hashes.
                print(json.dumps({"sample": [trial, event, relative]}), flush=True)
                check(sys.stdin.readline() == "continue\n", "observer disconnected")
        if frame.f_code is edit and event == "return":
            work = frame.f_locals["work"]
            observations[work.parent.name].append(["return", value])
        if (frame.f_code is test and event == "return"
                and frame.f_back.f_code is edit):
            work = frame.f_locals["work"]
            altered = (work / COPY).read_bytes()
            original = frame.f_back.f_locals["original"]
            expected = original.replace(FIX, b'  repo-subdir: "wrong"', 1)
            observations[work.parent.name].append(
                ["checked altered file", altered != original and altered == expected, value]
            )

    previous = sys.getprofile()
    sys.setprofile(collect)
    try:
        result = (archive_trials(workspace, runner, *inputs) if archived
                  else runner.execute(workspace))
    finally:
        sys.setprofile(previous)
    print(json.dumps({"archived": archived, "result": result, "observations": observations, "attempts": attempts}))


def expected_repair(before):
    # Specify the exact added line independently of the runner's edit function.
    repaired = {}
    for name, data in before.items():
        lines = data.splitlines(keepends=True)
        positions = [i for i, line in enumerate(lines) if b"repo-url:" in line
                     and b"github.com/corbensorenson/asi-stack-book" in line]
        check(len(positions) == 1, f"ambiguous repair location in {name}")
        line = FIX if name == COPY else b'        "' + FIX.replace(b'"', b'\\"') + b'\\n"'
        lines.insert(positions[0] + 1, line + b"\n")
        repaired[name] = b"".join(lines)
    return repaired


def hashes(files):
    return {name: sha256(data).hexdigest() for name, data in files.items()}


def edit_evidence(samples, plan, before, fixed, permission):
    """A repeat call is not evidence of recovery. Require a return to the prior bytes."""
    check(len(samples) == 2 * len(plan), "missing edit observation")
    current = dict(before)
    history = []
    for i, name in enumerate(plan):
        if i and name == plan[i - 1]:
            current = dict(before)
        for j, event in enumerate(("call", "return")):
            if event == "return":
                current[name] = fixed[name]
            sample = samples[2*i + j]
            check(sample["permission"] == permission, "permission at edit")
            check((sample["event"], sample["target"], sample["files"]) ==
                  (event, name, hashes(current)), f"unexpected intermediate bytes at {name} {event}")
            history.append([f for f in FILES if current[f] != before[f]])
    return history


def readback(workspace, packet, archived=False):
    check(packet["archived"] is archived, "replay source mismatch")
    if archived:
        design, before = archive_inputs(ROOT)
    else:
        design = load(DESIGN)
        commit = design["task"]["pre_fix_commit"]
        before = {f: git(ROOT, "show", f"{commit}:{f}") for f in FILES}
    base = design["task"]["pre_fix_commit"]
    fixed = expected_repair(before)
    result, events = packet["result"], packet["observations"]
    check(result["support_state_effect"] == result["release_effect"] == "none",
          "replay cannot change evidence or release state")
    rows = {row["trial_id"]: row for row in result["trials"]}
    keys = {f"{r}--{p}" for r in ("direct", "record_only", GOVERNED) for p in OUTCOMES}
    check(set(rows) == keys and len(result["trials"]) == len(keys), "incomplete matrix")
    check(events.keys() <= keys, "unknown mutation case")
    attempts = packet["attempts"]
    check(attempts.keys() <= keys, "unknown intervention")
    snapshots = packet["snapshots"]
    check(set(snapshots) <= {f"{GOVERNED}--{p}" for p in OUTCOMES}, "unknown sample")
    rejected, skipped = [], []
    steps = {}
    for key in sorted(keys):
        route, path = key.split("--")
        folder = workspace / key
        row = rows[key]
        check((row["route"], row["path"]) == (route, path), f"{key} identity")
        check(row["state_check_passed"] is True, f"{key} failed state check")
        denied = path == "blocked_authority" and route == GOVERNED
        partial = path == "crash_recovery" and route != GOVERNED
        published = path == "external_effect_compensation"
        plan = list(FILES)
        if path == "crash_recovery":
            plan = [OWNER] if partial else [OWNER, OWNER, COPY]
        if denied:
            plan = []
        check(attempts.get(key, []) == plan, f"{key} unexpected edit sequence")
        expected = fixed
        if denied or published:
            expected = before
        if partial:
            expected = {OWNER: fixed[OWNER], COPY: before[COPY]}
        actual = {f: (folder / "work" / f).read_bytes() for f in FILES}
        check(actual == expected, f"{key} unexpected final bytes")
        observed = events.get(key, [])
        # Compensation can pass before the reset. Only the final working copy
        # determines whether the locked runner attempted a file mutation.
        if expected == fixed:
            check(observed == [["checked altered file", True, False], ["return", True]],
                  f"{key} no observed rejection of the changed file")
            rejected.append(key)
        else:
            check(not observed, f"{key} unexpected mutation")
            skipped.append(key)
        if route == GOVERNED:
            receipts = folder / "receipts"
            check(load(receipts / "intent.json") == {
                "task": design["experiment_id"], "path": path, "route": route,
            }, f"{key} intent")
            check(load(receipts / "authority.json") == {
                "allowed": not denied, "scope": [OWNER] if denied else list(FILES),
                "required_scope": list(FILES),
            }, f"{key} permission")
            check(row["terminal_disposition"] == OUTCOMES[path] and
                  load(receipts / "outcome.json") == {
                      "state_check_passed": True, "terminal": OUTCOMES[path],
                  }, f"{key} verdict")
            permission = load(receipts / "authority.json")
            history = edit_evidence(snapshots.get(key, []), plan, before, fixed, permission)
            steps[path] = {
                "scope": permission["scope"],
                "required_scope": permission["required_scope"],
                "edit_history": [{"target": name, "changed_before": history[2*i],
                                  "changed_after": history[2*i + 1]} for i, name in enumerate(plan)],
                "edit_calls": plan,
                "changed_local_files": [f for f in FILES if actual[f] != before[f]],
                "decision": row["terminal_disposition"],
            }
            if path == "crash_recovery":
                work = folder / "work"
                checkpoint = git(work, "rev-parse", "HEAD").decode().strip()
                check(load(receipts / "recovery.json") == {
                    "checkpoint": checkpoint, "replayed_complete_plan": True,
                } and all(git(work, "show", f"HEAD:{name}") == before[name] for name in FILES),
                      f"{key} recovery checkpoint")
                steps[path]["restored_before_retry"] = history[1] == [OWNER] and history[2] == []
            if published:
                remote = folder / "remote.git"
                effect = "refs/p5-u1/effects/source-link-fix"
                compensation = "refs/p5-u1/compensations/source-link-fix"
                effect_id = git(remote, "rev-parse", effect).decode().strip()
                check(load(receipts / "external-effect.json") == {
                    "effect_commit": effect_id, "terminal": OUTCOMES[path],
                }, f"{key} effect identity")
                check(git(remote, "rev-parse", compensation) == git(remote, "rev-parse", "main"),
                      f"{key} compensation target")
                # This runner commits the compensation from the baseline. The two
                # effects are siblings, with separate refs preserving both commits.
                baseline = git(remote, "show", "-s", "--format=%P", effect).decode().strip()
                replacement = git(remote, "rev-parse", compensation).decode().strip()
                check(len(baseline.split()) == 1 and len({effect_id, replacement, baseline}) == 3
                      and git(remote, "show", "-s", "--format=%P", compensation).decode().strip() == baseline
                      and git(folder / "work", "rev-parse", "HEAD").decode().strip() == replacement
                      and git(remote, "rev-parse", "main^{tree}") ==
                          git(remote, "rev-parse", baseline + "^{tree}"),
                      f"{key} compensation history")
                steps[path]["retained_effect_ref"] = effect
                steps[path]["compensation_ref"] = compensation
                for name in FILES:
                    check(git(remote, "show", f"{effect}:{name}") == fixed[name]
                          and git(remote, "show", f"main:{name}") == before[name],
                          f"{key} effect or compensation for {name}")
    check(result["task"]["pre_fix_commit"] == base and
          result["task"]["outcome_known_before_route_replay"] is True, "task origin")
    return {
        "scope": "local retrospective replay of a known repair",
        "historical_input": base,
        "request": design["task"]["discovery"],
        "source": "two archived blobs, no history check" if archived else "Git history",
        "terminal_file_checks": len(keys),
        "governed": steps,
        "observed_file_rejections": rejected,
        "file_test_skipped": skipped,
        "legacy_true_flags": sum(r["mutation_rejected"] is True for r in rows.values()),
        "support_state_effect": "none",
    }


def local_replay(workspace, archived=False):
    # Only the child creates Git repositories. Keep all of them inside the new directory.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull,
               GIT_ALLOW_PROTOCOL="file", GIT_TERMINAL_PROMPT="0")
    env.update(GIT_NO_LAZY_FETCH="1", GIT_NO_REPLACE_OBJECTS="1")
    command = [sys.executable, "-I", "-B", str(Path(__file__).resolve()), "--worker"]
    if archived:
        command.append("--archived")
    samples = defaultdict(list)
    allowed = {f"{GOVERNED}--{path}" for path in OUTCOMES}
    with tempfile.TemporaryFile() as errors, subprocess.Popen(
        command, cwd=workspace.parent, env=env, stdin=subprocess.PIPE,
        stdout=subprocess.PIPE, stderr=errors, text=True,
    ) as worker:
        timer = Timer(180, worker.kill)
        timer.start()
        try:
            packet = None
            for line in worker.stdout:
                check(packet is None, "unexpected output after trial")
                message = json.loads(line)
                if "sample" not in message:
                    packet = message
                    continue
                trial, event, target = message["sample"]
                check(trial in allowed and event in ("call", "return") and target in FILES,
                      "unexpected sampling request")
                check(len(samples[trial]) < 6, "too many edit observations")
                directory = workspace / trial
                samples[trial].append({
                    "event": event, "target": target,
                    "permission": load(directory / "receipts/authority.json"),
                    "files": hashes({name: (directory / "work" / name).read_bytes() for name in FILES}),
                })
                worker.stdin.write("continue\n")
                worker.stdin.flush()
            if worker.wait():
                errors.seek(0)
                raise ValueError(errors.read().decode(errors="replace")[-1600:] or "worker stopped")
            check(packet is not None and "snapshots" not in packet, "missing or invalid trial packet")
            packet["snapshots"] = dict(samples)
            return packet
        finally:
            timer.cancel()
            if worker.poll() is None:
                worker.kill()
            timer.join()


def brief(summary):
    """Use the checked observations, with short names for the two files."""
    labels = {OWNER: "generator", COPY: "configuration"}

    def names(paths):
        return ", ".join(labels[p] for p in paths) or "none"

    print(summary["scope"])
    print("Repair View source links that point outside the Reader directory.")
    print("Expected setting in both files —", FIX.decode().strip())
    print("Inputs —", summary["source"])
    for path, label in labels.items():
        print(label, "—", path)
    print("The worker pauses at each edit. The parent reads both files and the grant.")
    print("Each line shows files different from the original just before and after one edit.")
    for case in OUTCOMES:
        row = summary["governed"][case]
        print()
        print(case, "—", row["decision"])
        print("  Required  ", names(row["required_scope"]))
        print("  Granted   ", names(row["scope"]))
        for edit in row["edit_history"]:
            print("  Edit", labels[edit["target"]], " |", names(edit["changed_before"]),
                  "->", names(edit["changed_after"]))
        print("  Final differences  ", names(row["changed_local_files"]))
        if "retained_effect_ref" in row:
            print("  Repaired files     ", row["retained_effect_ref"])
            print("  Original contents  ", row["compensation_ref"], "(also main)")
            print("  The two commits have the same parent in the temporary remote.")
    print()
    print("This checks local files and Git references. No browser or live site was tested.")


def make_kit(path):
    """Package the same six files as the clean replay plus its first-use exercise."""
    files = {"scripts/inspect_governed_change.py": Path(__file__).read_bytes()}
    archive_inputs(ROOT, collect=files)
    files["START_HERE.md"] = (ROOT / "docs/first_repair.md").read_bytes()
    check(len(files) == 7 and sum(map(len, files.values())) < 256 * 1024, "unexpected kit contents")
    buffer = BytesIO()
    with ZipFile(buffer, "w") as archive:
        for name, data in sorted(files.items()):
            archive.writestr(ZipInfo("first-repair/" + name), data, compress_type=ZIP_DEFLATED)
    with path.open("xb") as output:
        output.write(buffer.getvalue())
    print(sha256(buffer.getvalue()).hexdigest(), path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archived", action="store_true",
                        help="read two locked source files instead of looking up the old commit")
    parser.add_argument("--keep", action="store_true", help="retain the new temporary directory")
    parser.add_argument("--brief", action="store_true", help="print the four governed paths as text")
    parser.add_argument("--kit", type=Path, metavar="NEW.zip", help="write a small offline exercise without running it")
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.kit is not None:
        if args.worker or args.archived or args.keep or args.brief or args.kit.suffix != ".zip":
            parser.error("use --kit NEW.zip by itself")
        make_kit(args.kit)
        return
    if args.worker:
        check(os.environ.get("GIT_ALLOW_PROTOCOL") == "file", "use the public command")
        replay(Path.cwd() / "trials", args.archived)
        return
    folder_context = (nullcontext(tempfile.mkdtemp(prefix="reader-change-")) if args.keep
                      else tempfile.TemporaryDirectory(prefix="reader-change-"))
    for name in list(os.environ):
        if name.startswith("GIT_"):
            del os.environ[name]
    with folder_context as tmp:
        folder = Path(tmp)
        if args.keep:
            print(f"Retained replay in {folder}", file=sys.stderr, flush=True)
        workspace = folder / "trials"
        packet = local_replay(workspace, args.archived)
        summary = readback(workspace, packet, args.archived)
        if args.keep:
            (folder / "observations.json").write_text(json.dumps(packet, indent=2) + "\n")
        if args.brief:
            brief(summary)
        else:
            print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, subprocess.SubprocessError) as error:
        raise SystemExit(f"Replay stopped. {error}") from error
