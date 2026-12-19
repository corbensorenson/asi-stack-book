"""Verify a published comparison offline with its original scoring code and evidence."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

from book_rehearsal import budget, remove_workspace, workspace
from repository_custody import historical_files, offline_git_environment, verify_revision
from validation_runtime import execute_guarded, run_directory

ROOT = Path(__file__).resolve().parents[1]
HISTORY = ROOT / "experiments/publication_history"
STUDIES = Path("experiments/knowledge_graph_navigation")
DORY_POLICY = "agent/passages/products/evidence-registry/dory-serving-depth/anchors/eligible-depth-policy.json"
MIB = 1024 * 1024
READER = "reader-decisions-2026-11-29"
READER_IMPORTS = ("project-evidence-2026-11-29/run.py",)
RETEST_IMPORTS = (READER + "/compare.py", *READER_IMPORTS)
# The direct comparison loads the prior scorer, oracle and panel files.
SIBLINGS = {
    "downstream-release-2026-11-29": (),
    "release-trace-direct-2026-11-29": ("downstream-release-2026-11-29",),
    READER: READER_IMPORTS,
    "scifact-dory-handoff-2026-11-29": RETEST_IMPORTS,
    "dory-compact-citation-2026-11-30": RETEST_IMPORTS,
}


def capture(command, cwd, work, seconds):
    log = run_directory(ROOT, "comparison-check")
    owned = log.lstat()
    output = log / "stdout"

    def check():
        if budget(work) > 16 * MIB:
            raise ValueError("comparison workspace exceeded 16 MiB")

    env = offline_git_environment()
    env.pop("PYTHONPATH", None)
    env.update(TMPDIR=str(work), PYTHONDONTWRITEBYTECODE="1")
    result = execute_guarded(command, cwd=cwd, source_root=ROOT, log=output,
                             stderr_log=log / "stderr", timeout=seconds, max_log_bytes=MIB,
                             environment=env, check_resources=check)
    if result["status"] != "passed" or result["log_truncated"]:
        reason = result["diagnostic_id"] if result["status"] != "passed" else "truncated output"
        (log / "result.json").write_text(json.dumps(result, indent=2) + "\n")
        raise ValueError(f"Comparison failed ({reason}). Inspect {log}")
    data = output.read_bytes()
    remove_workspace(log, owned)
    return data


def stage(name, revision, target):
    if name not in SIBLINGS:
        raise ValueError("review the comparison's scorer dependencies before replay")
    verify_revision(revision, root=ROOT)
    paths = [str(STUDIES / item) for item in (name, *SIBLINGS[name])]
    inventory = capture(["git", "--literal-pathspecs", "ls-tree", "-rz", revision, "--", *paths],
                        ROOT, target, 30)
    names = []
    for entry in inventory.split(b"\0"):
        if not entry:
            continue
        metadata, path = entry.decode().split("\t", 1)
        if (not re.fullmatch(r"100(?:644|755) blob [0-9a-f]{40}", metadata)
                or not any(path == prefix or path.startswith(prefix + "/") for prefix in paths)):
            raise ValueError(f"Unexpected comparison entry {path!r}")
        names.append(path)
    files = historical_files(revision, names, root=ROOT, max_bytes=8 * MIB)
    size = sum(map(len, files.values()))
    if size > 8 * MIB:
        raise ValueError("comparison inputs exceed 8 MiB after expanding duplicate files")
    budget(target, incoming=size)
    for path, data in files.items():
        destination = target / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as stream:
            stream.write(data)
    return size


def verify_dory_rows(packet, revision):
    columns = ["workload", "depth", "accepted", "attempted", "p95_seconds",
               "peak_reserved_kv_mib", "seconds_per_accepted"]
    path = "experiments/dory_serving_depth/results.json"
    original = json.loads(historical_files(revision, [path], root=ROOT, max_bytes=16 * MIB)[path])
    expected = [[row[column] for column in columns] for row in original["summary"]]
    checkpoint = packet["fixed_checkpoint"]
    if checkpoint["columns"] != columns or checkpoint["rows"] != expected:
        raise ValueError(f"Dory measurement differs from the retained run at {revision}")


def verify(name, record, bundle):
    revision = record["results_commit"]
    with workspace(ROOT) as target:
        staged = stage(name, revision, target)
        study = target / STUDIES / name
        receipt = json.loads((study / "retained/live-verification.json").read_text())
        if receipt["revision"] != record["site_commit"]:
            raise ValueError(f"{name}: wrong publication revision")
        for route, digest in receipt["routes"].items():
            if bundle.getinfo(digest).file_size > 16 * MIB:
                raise ValueError(f"Published route exceeds 16 MiB: {route}")
            body = bundle.read(digest)
            if hashlib.sha256(body).hexdigest() != digest:
                raise ValueError(f"{name}: altered bytes for {route}")
            if route == DORY_POLICY:
                verify_dory_rows(json.loads(body), record["site_commit"])
        replayed = 0
        for scores, inputs in (("scores.json", "retained"), ("initial-scores.json", "initial"),
                               ("repeat-scores.json", "repeat")):
            expected = study / scores
            if expected.exists():
                result = capture([sys.executable, "-B", "score.py", inputs], study, target, 120)
                if json.loads(result) != json.loads(expected.read_text()):
                    raise ValueError(f"{name}: {scores} failed to reproduce")
                replayed += 1
        if replayed == 0:
            raise ValueError(f"{name}: missing original score file")
    print(f"Verified {name} at {revision[:12]} ({len(receipt['routes'])} published routes, "
          f"{replayed} score file{'s' if replayed != 1 else ''}, {staged} staged bytes)")


def main():
    records = json.loads((HISTORY / "comparisons.json").read_text())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("comparison", choices=["all", *records])
    parser.add_argument("--bundle", type=Path, default=HISTORY / "verified-routes.zip")
    args = parser.parse_args()
    with ZipFile(args.bundle) as bundle:
        for key, record in records.items():
            if args.comparison in ("all", key):
                verify(key, record, bundle)


if __name__ == "__main__":
    main()
