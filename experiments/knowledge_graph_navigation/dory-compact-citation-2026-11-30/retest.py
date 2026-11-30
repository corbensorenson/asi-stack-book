"""Run a matched Dory comparison using the previous and verified public editions."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "reader-decisions-2026-11-29"))
from compare import ARMS, BOOK, DORY, DORY_MEASURE, DORY_POLICY, MODELS, REG, load, snapshot

BASELINE = "12f4a018a47dbcb48adaf4b9d4b969f00e787f4c"
PROJECTS = ("warm-cache", "tight-kv", "exact-ledger", "migration")
CHAPTER = "chapters/fast-generation-architectures.html"
RAW_STUDY = REG + "dory-serving-depth.json"
READER = HERE.parent / "project-evidence-2026-11-29/read.py"
CATALOG = {
    "index.html": "The ASI Stack home",
    "llms.txt": "Agent entry and reading instructions",
    "agent-index.json": "Agent index",
    "agent/project-mining.json": "Mine project findings",
    "agent/findings/choose-loop-depth.json": "Choose the shallowest eligible loop depth",
    REG + "index.html": "Evidence Registry",
    REG + "research-comparisons.html": "Research comparisons",
    DORY_POLICY: "Dory selection policy eligibility gates and local lookup and reconciliation",
    DORY_MEASURE: "Dory fixed checkpoint measurements and loop serving costs",
    DORY: "Dory workstation fixed checkpoint study and local lookups and reconciliation",
    RAW_STUDY: "Raw Dory trials and measurements",
    CHAPTER: "Fast Generation Architectures full chapter and Dory measurement",
    "reader/first-lesson.html": "Reader first lesson and local serving depth example",
    "reader/chapters/unit-19-routing-and-replaceable-cognitive-substrates.html":
        "Reader recurring depth policy and Dory comparison",
}


def write(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def participant(output, task, model, project, arm):
    trial = output / f"{model}--{project}--{arm}"
    shutil.copytree(HERE / "projects" / project, trial)
    (trial / ".snapshot").write_text(str(output / "snapshots" / arm) + "\n")
    write(trial / "catalog.json", CATALOG)
    shutil.copyfile(READER, trial / "read.py")
    command = [
        os.environ["CODEX_APP_RUNTIME_CLI_PATH"], "-a", "never",
        "--enable", "skip_host_skill_discovery", "--enable", "omit_skill_descriptions", "--disable", "skill_search",
        "exec", "--ephemeral", "--ignore-user-config", "--skip-git-repo-check", "-C", str(trial),
        "-s", "workspace-write", "--model", model, "-c", 'model_reasoning_effort="high"',
        "-c", "mcp_servers={}", "-c", "sandbox_workspace_write.network_access=false", "--json", task,
    ]
    events = trial / "events.jsonl"
    with events.open("wb") as stream, (trial / "errors.txt").open("wb") as errors:
        try:
            status = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=stream, stderr=errors,
                                    timeout=360).returncode
        except subprocess.TimeoutExpired:
            status = "timeout"
    write(trial / "status.json", dict(model=model, project=project, arm=arm, exit=status))
    print(f"{model} {project} {arm} {status}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--baseline-artifact", type=Path, required=True)
    parser.add_argument("--baseline-receipt", type=Path, required=True)
    parser.add_argument("--live-artifact", type=Path, required=True)
    parser.add_argument("--live-receipt", type=Path, required=True)
    args = parser.parse_args()
    baseline, live = load(args.baseline_receipt), load(args.live_receipt)
    if baseline["revision"] != BASELINE or live["revision"] == BASELINE:
        raise ValueError("Expected distinct baseline and live revisions")
    output = args.directory.resolve()
    snapshots = output / "snapshots"
    snapshots.mkdir(parents=True)
    baseline_hashes = {path: dict(sha256=digest) for path, digest in baseline["routes"].items()}
    previous = snapshot(snapshots / "previous", args.baseline_artifact, CATALOG,
                        retained=dict(revision=BASELINE, sources=baseline_hashes))
    revised = snapshot(snapshots / "revised", args.live_artifact, CATALOG, live=live)
    policy = load(snapshots / "revised" / DORY_POLICY)
    if (policy.get("compact_citation") != BOOK + DORY_POLICY
            or policy["fixed_checkpoint"]["worked_lookup_screen"]["eligible_depths"] != [1, 2, 4]
            or "without opening the chapter" not in policy["reading"]["answer"]):
        raise ValueError("The exact live packet is missing the worked screen or citation guidance")
    task = (HERE / "task.md").read_text()
    write(output / "source-manifest.json", dict(previous=previous, revised=revised,
                                              prompt_sha256=hashlib.sha256(task.encode()).hexdigest()))
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(participant, output, task, *trial) for trial in product(MODELS, PROJECTS, ARMS)]
        for future in futures:
            future.result()


if __name__ == "__main__":
    main()
