"""Run fresh SciFact and Dory briefs against matched, verified book snapshots."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from io import BytesIO
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile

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
PROTOCOL_PATH = "experiments/scifact_three_papers/protocol.md"
PROTOCOL_URL = (
    "https://raw.githubusercontent.com/corbensorenson/asi-stack-book/"
    "c965253fceea696df439dbd60bf8fbe54220d725/" + PROTOCOL_PATH
)
SCIFACT_REPLAY = REG + "three-paper-selection-replay.zip"


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def participant(output, task, model, project, arm):
    base = output / f"{model}--{project}--{arm}"
    shutil.copytree(HERE / "projects" / project, base)
    (base / ".snapshot").write_text(str((output / "snapshots" / arm).resolve()))
    write(base / "catalog.json", CATALOG)
    write(base / "external.json", {PROTOCOL_URL: PROTOCOL_PATH})
    shutil.copyfile(READER, base / "read.py")
    command = [
        os.environ["CODEX_APP_RUNTIME_CLI_PATH"], "-a", "never", "exec", "--ephemeral",
        "--ignore-user-config", "--skip-git-repo-check", "-C", str(base.resolve()),
        "-s", "workspace-write", "--model", model, "-c", 'model_reasoning_effort="high"',
        "-c", "mcp_servers={}", "--json", task,
    ]
    with (base / "events.jsonl").open("wb") as stream, (base / "errors.txt").open("wb") as errors:
        try:
            status = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=stream, stderr=errors,
                                    timeout=360).returncode
        except subprocess.TimeoutExpired:
            status = "timeout"
    write(base / "status.json", dict(model=model, project=project, arm=arm, exit=status))
    print(f"{model} {project} {arm} {status}", flush=True)


def add_protocol(snapshots, manifest, archive, protocol):
    with ZipFile(archive) as bundle:
        with ZipFile(BytesIO(bundle.read("site/" + SCIFACT_REPLAY))) as replay:
            if replay.read(PROTOCOL_PATH) != protocol:
                raise ValueError("The pinned protocol differs from a tested replay")
    destination = snapshots / PROTOCOL_PATH
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(protocol)
    manifest["sources"][PROTOCOL_PATH] = dict(
        url=PROTOCOL_URL, sha256=hashlib.sha256(protocol).hexdigest(), bytes=len(protocol))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--baseline-artifact", type=Path, required=True)
    parser.add_argument("--live-artifact", type=Path, required=True)
    parser.add_argument("--live-receipt", type=Path, required=True)
    parser.add_argument("--task", choices=("task.md", "task-url.md"), default="task.md")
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
    protocol = subprocess.check_output(["curl", "-fsSL", "--max-time", "20", PROTOCOL_URL])
    add_protocol(snapshots / "previous", previous, args.baseline_artifact, protocol)
    add_protocol(snapshots / "revised", revised, args.live_artifact, protocol)
    write(output / "source-manifest.json", dict(previous=previous, revised=revised))
    task = (HERE / args.task).read_text()
    write(output / "prompt-receipt.json", dict(file=args.task, sha256=hashlib.sha256(task.encode()).hexdigest()))
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(participant, output, task, *trial) for trial in product(MODELS, PROJECTS, ARMS)]
        for future in futures:
            future.result()


if __name__ == "__main__":
    main()
