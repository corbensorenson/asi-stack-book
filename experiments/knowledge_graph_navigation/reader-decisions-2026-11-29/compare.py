"""Compare the historical and live homepage on matched project briefs."""

import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / "project-evidence-2026-11-29"
sys.path.insert(0, str(PREVIOUS))
from run import ADDED, BOOK, COMMON, MODELS, REG, sha

ARMS = ("previous", "revised")
PROJECTS = ("labels", "mirror", "abstracts", "lookups")
TRACE_POLICY = "agent/passages/" + REG + "study-matched-release/anchors/compare-your-release-trace.json"
SCIFACT_DIAGNOSTICS = "agent/passages/" + REG + "study-citation-retrieval/anchors/citation-certification-failures.json"
PREVIOUS_WEB = ROOT.parent / "compact-home-2026-11-29"
DORY = REG + "dory-serving-depth.html"
DORY_POLICY = "agent/passages/" + REG + "dory-serving-depth/anchors/eligible-depth-policy.json"
DORY_MEASURE = "agent/sections/fast-generation-architectures/fixed-checkpoint-depth-measurement.json"
HISTORY = "agent/passages/" + REG + "study-matched-release/anchors/release-crossover-decision.json"
CATALOG = COMMON | ADDED | {
    SCIFACT_DIAGNOSTICS: "Why SciFact releases fail citation certification",
    DORY: "Local Dory fixed checkpoint serving depth exact lookup reconciliation memory latency",
    DORY_POLICY: "Choose the shallowest eligible Dory serving depth",
    DORY_MEASURE: "Dory local measured lookup reconciliation and reserved KV",
    HISTORY: "Historical crossover case stable gateway p95 threshold",
    "reader/quickstart.html": "Reader first sitting and evidence exercise",
}
CURRENT = CATALOG | {
    REG+"release-crossover-result.html": "Brief historical release crossover result",
    "reader/first-lesson.html": "Reader first lesson release citation and model depth",
}


def load(path):
    return json.loads(path.read_text())


def snapshot(target, archive, titles, *, live=None, retained=None):
    target.mkdir()
    records = {}
    with ZipFile(archive) as tested:
        revision = json.loads(tested.read("site/agent-index.json"))["source_commit"]
        if live and live["revision"] != revision or retained and retained["revision"] != revision:
            raise ValueError(f"Unexpected artifact revision {revision}")
        for path in titles:
            body = tested.read("site/"+path)
            digest = sha(body)
            if retained and path in retained["sources"] and retained["sources"][path]["sha256"] != digest:
                raise ValueError("Historical source changed: " + path)
            if live:
                delivered = subprocess.check_output(["curl", "-fsSL", "--retry", "2", "--max-time", "20",
                                                     BOOK+path+"?retest="+revision])
                if delivered != body or (path in live["routes"] and live["routes"][path] != digest):
                    raise ValueError("Live source differs from tested artifact: " + path)
            out = target/path
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(body)
            records[path] = dict(url=BOOK+path, sha256=digest, bytes=len(body))
    return dict(revision=revision, sources=records)


def participant(output, model, project, arm):
    base = output / f"{model}--{project}--{arm}"
    shutil.copytree(ROOT/"projects"/project, base)
    (base/".snapshot").write_text(str((output/"snapshots"/arm).resolve()))
    (base/"catalog.json").write_text(json.dumps(CURRENT if arm == "revised" else CATALOG))
    shutil.copyfile(PREVIOUS/"read.py", base/"read.py")
    cmd = [os.environ["CODEX_APP_RUNTIME_CLI_PATH"], "-a", "never", "exec", "--ephemeral",
           "--ignore-user-config", "--skip-git-repo-check", "-C", str(base.resolve()),
           "-s", "workspace-write", "--model", model, "-c", 'model_reasoning_effort="high"',
           "-c", "mcp_servers={}", "--json", (ROOT/"task.md").read_text()]
    with (base/"events.jsonl").open("wb") as stream, (base/"errors.txt").open("wb") as errors:
        try:
            status = subprocess.run(cmd, stdin=subprocess.DEVNULL, stdout=stream, stderr=errors,
                                    timeout=360).returncode
        except subprocess.TimeoutExpired:
            status = "timeout"
    print(f"{model} {project} {arm} {status}", flush=True)
    (base/"status.json").write_text(json.dumps(dict(model=model, project=project, arm=arm, exit=status))+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--baseline-artifact", type=Path, required=True)
    parser.add_argument("--live-artifact", type=Path, required=True)
    parser.add_argument("--live-receipt", type=Path, required=True)
    args = parser.parse_args()
    args.directory.mkdir()
    snapshots = args.directory/"snapshots"
    snapshots.mkdir()
    baseline = snapshot(snapshots/"previous", args.baseline_artifact, CATALOG,
                        retained=load(PREVIOUS_WEB/"retained/source-manifest.json")["compact_home"])
    candidate = snapshot(snapshots/"revised", args.live_artifact, CURRENT, live=load(args.live_receipt))
    tool = REG + "release-trace.py"
    bodies = [(snapshots / side / tool).read_bytes() for side in ARMS]
    prior_code, current_code = [ast.Module(body=ast.parse(body).body[1:], type_ignores=[]) for body in bodies]
    if ast.dump(prior_code) != ast.dump(current_code):
        raise ValueError("The executable release analyzer statements changed")
    (args.directory/"source-manifest.json").write_text(
        json.dumps(dict(previous=baseline, revised=candidate), indent=2)+"\n")
    with ThreadPoolExecutor(max_workers=6) as pool:
        tasks = [pool.submit(participant, args.directory, *trial) for trial in itertools.product(MODELS, PROJECTS, ARMS)]
        for task in tasks:
            task.result()


if __name__ == "__main__":
    main()
