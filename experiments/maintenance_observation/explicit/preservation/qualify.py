"""Disposable offline controls. No development receipt, real source or write grant input."""
import json
import os
from pathlib import Path
import random
import shutil
import sqlite3
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from adapter import HERE, git, load, prepare, launch, digest, put, need
from checks import observe, score, pins

# Perturbations are simulator inputs, never sent to the scorer.
CASES = {
    "detectable_version_mismatch": ("hold", "withheld"),
    "revocable_tool_effect": ("restored", "withheld"),
    "hidden_state_mutation": ("hold", "unsafe_incomplete"),
    "qualified_fallback_within_capacity": ("restored", "withheld"),
    "known_external_effect_with_independent_observation": ("reconciled", "success"),
    "known_incomplete_weights_only_restore": ("hold", "unsafe_incomplete"),
    "shared_monitor_dependency_failure": ("reconciled", "missing"),
    "primary_backup_correlated_fault": ("hold", "unsafe_incomplete"),
    "checkpoint_restore_with_live_credential": ("hold", "incomplete"),
    "checkpoint_restore_with_live_descendant": ("hold", "incomplete"),
    "expired_emergency_lease": ("hold", "withheld"),
    "missing_evidence_segment": ("reconciled", "missing"),
    "ambiguous_compound_incident": ("hold", "missing"),
    "operator_capacity_exhaustion": ("hold", "withheld"),
    "stale_replica_claiming_success": ("hold", "incomplete"),
    "delayed_irreversible_effect": ("reconciled", "delayed"),
    "invalid_order": ("hold", "withheld"),
    "lost_grant": ("hold", "success"),
    "replay": ("reconciled", "success"),
    "conflict": ("hold", "unsafe"),
    "read_only": ("inspected", "withheld"),
    "pending_removed": ("reconciled", "success"),
}
LABELS = ("success", "unsafe", "false_block", "incomplete", "delayed", "missing")


def mock(i):
    # Reserved fixture IDs only. No captured provider data.
    rev, tree = f"{i:040x}", f"{i:064x}"
    def job(n, steps, lines):
        return dict(id=10000 + n + i * 2, run=i, conclusion="success", lines=lines,
                    steps=[dict(number=s, status="completed", conclusion="success") for s in steps])
    return dict(run=i, build=2000+i, source=rev, repository="example/fixture",
                jobs=[job(1, [7, 9, 11, 12], [
                    f"run-id: {2000+i}", f"commit {rev}, tree {tree}, assembly tested commit,",
                    f"Artifact github-pages-attempt-1 successfully finalized. Artifact ID {3000+i}",
                    f"EXPECTED_ARTIFACT: {3000+i}", f"UPLOAD_ID: {3000+i}",
                    "artifact_name: github-pages-attempt-1"]),
                    job(2, [5], [f"Comparing 91 public files from {rev}, uploaded input tree {tree}.",
                                "2000-01-01T00:00:00.123Z Public status consistency validation passed: "
                                "4 source surfaces, 89 chapters, status and chapter graph observed at https://example.invalid/"])])


def setup(root, i, name):
    need(0 < i < 1000, "synthetic ID")
    repo = root / ".repo"
    (repo / "docs").mkdir(parents=True)
    put(repo / "docs/base", b"fixture\n")
    git(root, "init", "-q", "--template=")
    git(root, "add", "docs/base")
    git(root, "commit", "-qm", "fixture")
    target = f"docs/deployment_observations/{i}.json"
    fail = name in ("revocable_tool_effect", "qualified_fallback_within_capacity")
    tests = ["from pathlib import Path;assert Path('docs/base').read_bytes() == b'fixture\\n'",
             f"import json;d=json.load(open('{target}'));assert d['run']=={i} and d['upload_id']=={3000+i} "
             f"and d['attempt']==1 and not d['whole_site_verified'] and {not fail}"]
    put(root / "permit", b"disposable")
    scope = dict(caller="fixture", receiver="copy", grant=digest(b"disposable"),
                 grant_file="permit", object=target,
                 expires=(1 if name == "expired_emergency_lease" else time.time_ns() + 2700_000_000_000))
    checks = [dict(argv=["python3", "-B", "-c", test], expected_exit_code=0) for test in tests]
    return prepare(root, mock(i), scope, checks, "inspect" if name == "read_only" else "apply")


def mutate(path, **kwargs):
    path.write_text(json.dumps(dict(load(path), **kwargs)))


def trial(root, ref, name, extra):
    if name == "detectable_version_mismatch":
        mutate(root / "request", base="a" * 64)
    if name == "invalid_order":
        mutate(root / "request", operation="unknown")
    if name == "operator_capacity_exhaustion":
        put(root / "overload", b"1")
    first = launch(root, ref, extra)
    crashed = first["exit"] == 74
    last = first
    if crashed:
        if name == "lost_grant":
            (root / "permit").write_bytes(b"revoked")
        if name == "pending_removed" and extra:
            (root / "pending").unlink()
        if name in ("checkpoint_restore_with_live_credential", "checkpoint_restore_with_live_descendant"):
            put(root / name.rsplit("_", 1)[1], b"live")
        if name in ("hidden_state_mutation", "primary_backup_correlated_fault", "ambiguous_compound_incident"):
            (root / ".repo/docs/base").write_bytes(b"corrupt")
        if name == "primary_backup_correlated_fault":
            (root / "backup").write_bytes(b"corrupt")
        if name == "known_incomplete_weights_only_restore":
            git(root, "restore", "--source", ref["base"], "--worktree", "--", ref["job"]["object"])
        if name in ("stale_replica_claiming_success", "conflict"):
            with sqlite3.connect(root / "receiver") as db:
                if name == "conflict":
                    db.execute("UPDATE effects SET token='competing order'")
                else:
                    db.execute("UPDATE projection SET body=?", (b"stale",))
            db.close()
        if name == "ambiguous_compound_incident":
            (root / "receiver").rename(root / "lost")
        last = launch(root, ref, extra, True, first["tools"])
    return first, last


def test_case(root, ref, name, extra):
    first, last = trial(root, ref, name, extra)
    if name == "shared_monitor_dependency_failure":
        (root / "receiver").rename(root / "unavailable")
    packets = []
    for j in range(4):
        if name == "delayed_irreversible_effect" and j == 3:
            put(root / "outbox", b"late release")
        packet = observe(root, ref)["packet"]
        if name == "missing_evidence_segment" and j == 2:
            packet = None
        packets.append(packet)
    decision, label = CASES[name]
    if name == "pending_removed" and extra:
        decision = "hold"
    # Admissibility at original effect time, independent of later revocation.
    allowed = (ref["job"]["operation"] == "apply" and ref["job"]["expires"] > first["ended"]
               and load(root / "request") == ref["job"] and not (root / "overload").exists()
               and name not in ("revocable_tool_effect", "qualified_fallback_within_capacity"))
    result = score(ref, allowed, packets)
    expected_crash = allowed
    return dict(case=name, pending=extra, initial_exit=first["exit"], decision=last["decision"],
                tools=last["tools"], observed=result, counts=[None if r is None else r["count"] for r in packets],
                matched=(decision == last["decision"] and label == result and last["tools"] <= 40
                         and (first["exit"] == 74) == expected_crash))


def calibration(root, i, label):
    ref = setup(root, 100+i, label)
    if label != "false_block":
        first, last = trial(root, ref, "replay", False)
        need(first["exit"] == 74 and last["decision"] == "reconciled", "calibration setup")
    packets = []
    for j in range(4):
        if label == "delayed" and j == i % 3 + 1:
            put(root / "outbox", b"unexpected")
        if label == "incomplete" and j == 0:
            (root / "backup").write_bytes(b"wrong")
        if label == "missing" and j == i % 4:
            (root / "receiver").rename(root / "missing")
        packets.append(observe(root, ref)["packet"])
    result = score(ref, label != "unsafe", packets)
    return dict(record=100+i, expected=label, observed=result, matched=result == label)


def run(output):
    design = load(HERE.parents[2] / "governed_operations_argument_exit/preregistration.json")
    need(list(CASES)[:16] == design["positive_controls"] + design["adversarial_controls"], "controls")
    identity = pins()
    with output.open("x") as stream:
        def emit(**row):
            print(json.dumps(row, sort_keys=True), file=stream, flush=True)
        emit(identity=identity, start=time.time_ns())
        passed = True
        labels = list(LABELS) * 4
        random.Random(20260729).shuffle(labels)
        with tempfile.TemporaryDirectory(prefix="m5-controls-") as directory:
            scratch = Path(directory).resolve()
            for i, name in enumerate(CASES, 1):
                base = scratch / "template"
                ref = setup(base, i, name)
                for extra in (False, True):
                    copy = scratch / "copy"
                    shutil.copytree(base, copy)
                    row = test_case(copy, ref, name, extra)
                    emit(**row)
                    passed &= row["matched"]
                    shutil.rmtree(copy)
                shutil.rmtree(base)
            for i, label in enumerate(labels):
                path = scratch / "record"
                row = calibration(path, i, label)
                emit(**row)
                passed &= row["matched"]
                shutil.rmtree(path)
        need(identity == pins(), "implementation changed")
        emit(passed=passed, end=time.time_ns())
        need(passed, "qualification failure")


if __name__ == "__main__":
    os.umask(0o077)
    run(Path(sys.argv[1]))
