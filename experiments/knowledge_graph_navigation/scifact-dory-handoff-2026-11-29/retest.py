"""Run fresh SciFact and Dory briefs against matched, verified book snapshots."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "reader-decisions-2026-11-29"
sys.path.insert(0, str(PREVIOUS))
from compare import ARMS, BOOK, CURRENT, MODELS, REG, load, snapshot

PROJECTS = ("screening", "strict-bound", "three-depths", "burst-depths")
CATALOG = CURRENT | {
    "chapters/fast-generation-architectures.html": "Fast generation architectures Dory depth measurement chapter",
    REG + "dory-serving-depth.json": "Raw Dory depth trial measurements",
}
BASELINE = "e1e7942d321f918389aba90a0abb298d43e1fd71"
READER = HERE.parent / "project-evidence-2026-11-29/read.py"


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def participant(output, model, project, arm):
    base = output / f"{model}--{project}--{arm}"
    shutil.copytree(HERE / "projects" / project, base)
    (base / ".snapshot").write_text(str((output / "snapshots" / arm).resolve()))
    write(base / "catalog.json", CATALOG)
    shutil.copyfile(READER, base / "read.py")
    command = [
        os.environ["CODEX_APP_RUNTIME_CLI_PATH"], "-a", "never", "exec", "--ephemeral",
        "--ignore-user-config", "--skip-git-repo-check", "-C", str(base.resolve()),
        "-s", "workspace-write", "--model", model, "-c", 'model_reasoning_effort="high"',
        "-c", "mcp_servers={}", "--json", (HERE / "task.md").read_text(),
    ]
    with (base / "events.jsonl").open("wb") as stream, (base / "errors.txt").open("wb") as errors:
        try:
            status = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=stream, stderr=errors,
                                    timeout=360).returncode
        except subprocess.TimeoutExpired:
            status = "timeout"
    write(base / "status.json", dict(model=model, project=project, arm=arm, exit=status))
    print(f"{model} {project} {arm} {status}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--baseline-artifact", type=Path, required=True)
    parser.add_argument("--live-artifact", type=Path, required=True)
    parser.add_argument("--live-receipt", type=Path, required=True)
    args = parser.parse_args()
    baseline = load(PREVIOUS / "retained/source-manifest.json")["revised"]
    live = load(args.live_receipt)
    if baseline["revision"] != BASELINE or live["revision"] == BASELINE:
        raise ValueError("Expected distinct baseline and live revisions")
    if live["revision"] != subprocess.check_output(
            ["git", "rev-parse", live["revision"]], text=True).strip():
        raise ValueError("Live revision is not in the source repository")
    output = args.directory.resolve()
    output.mkdir()
    snapshots = output / "snapshots"
    snapshots.mkdir()
    previous = snapshot(snapshots / "previous", args.baseline_artifact, CATALOG, retained=baseline)
    revised = snapshot(snapshots / "revised", args.live_artifact, CATALOG, live=live)
    write(output / "source-manifest.json", dict(previous=previous, revised=revised))
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(participant, output, *trial) for trial in product(MODELS, PROJECTS, ARMS)]
        for future in futures:
            future.result()


if __name__ == "__main__":
    main()
