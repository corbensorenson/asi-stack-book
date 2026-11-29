"""Match fresh project sessions on the exact tested public revision."""

from concurrent.futures import ThreadPoolExecutor
import argparse
import hashlib
import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
BOOK = "https://corbensorenson.github.io/asi-stack-book/"
REG = "products/evidence-registry/"
COHORT = ("calibration", "museum", "scholar", "transit")
MODELS = ("gpt-6.2-sol", "gpt-6.1-terra")
ARMS = ("ordinary", "project_mining")
COMMON = {
    "index.html": "The ASI Stack home",
    REG+"index.html": "Evidence Registry",
    REG+"research-comparisons.html": "Research comparisons",
    REG+"study-matched-release.html": "Release observer placement paired calls gateway direct trace analyzer",
    REG+"study-citation-retrieval.html": "Scientific citation retrieval where one or three papers fail citation certification SciFact",
    REG+"study-scientific-citation.html": "Scientific citation veto and release policies",
    REG+"study-crossed-receiver.html": "Receiver studies second observation",
    REG+"release-trace.py": "Shared release trace analyzer command and provenance ledger",
    REG+"scifact-certification-failures.json": "Why releases fail citation certification SciFact three papers",
    REG+"release-crossover-sensitivity.json": "Release crossover margin sensitivity table",
}
ADDED = {
    "llms.txt": "Agent entry and reading instructions",
    "agent/project-mining.json": "Mine the book for a project",
    "agent/project-mining/no-fit.json": "Coverage if no project finding fits",
    "agent/findings/shared-release-observations.json": "Price shared release observations gateway direct trace",
    "agent/findings/second-observation.json": "Add a second observation when status can be stale",
    "agent/findings/price-wider-citation-search.json": "Widen citation search only at a release-quality floor SciFact",
    "agent/topics/scifact.json": "SciFact study and case lookup catalog",
    "agent/passages/"+REG+"study-citation-retrieval/anchors/run-three-paper-selection.json": "Three-paper experiment",
    "agent/passages/"+REG+"study-matched-release/anchors/compare-your-release-trace.json": "Release trace analyzer policy",
    "agent/passages/"+REG+"study-matched-release/anchors/release-crossover-sensitivity.json": "Release crossover sensitivity",
}


def sha(body):
    return hashlib.sha256(body).hexdigest()


def snapshot(target, archive, receipt):
    revision = receipt["revision"]
    if len(revision) != 40:
        raise ValueError("Expected the exact deployed revision")
    target.mkdir()
    records = {}
    with ZipFile(archive) as tested:
        for path in COMMON | ADDED:
            body = subprocess.check_output(["curl", "-fsSL", "--retry", "2", "--max-time", "20",
                                            BOOK+path+"?study="+revision])
            if body != tested.read("site/"+path):
                raise ValueError(f"Public bytes differ from tested snapshot: {path}")
            out = target / path
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(body)
            records[path] = dict(bytes=len(body), sha256=sha(body), url=BOOK+path)
    return records


def participant(output, model, project, arm):
    base = output / f"{model}--{project}--{arm}"
    shutil.copytree(ROOT/"projects"/project, base)
    (base/".snapshot").write_text(str((output/"snapshot").resolve()))
    (base/"catalog.json").write_text(json.dumps(COMMON | (ADDED if arm == "project_mining" else {})))
    shutil.copyfile(ROOT/"read.py", base/"read.py")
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
    parser.add_argument("--artifact", type=Path, required=True)
    parser.add_argument("--live-receipt", type=Path, required=True)
    args = parser.parse_args()
    args.directory.mkdir()
    receipt = json.loads(args.live_receipt.read_text())
    recorded = snapshot(args.directory/"snapshot", args.artifact, receipt)
    (args.directory/"source-manifest.json").write_text(json.dumps(dict(**receipt, sources=recorded), indent=2)+"\n")
    with ThreadPoolExecutor(max_workers=6) as pool:
        tasks = [pool.submit(participant, args.directory, *trial) for trial in itertools.product(MODELS, COHORT, ARMS)]
        for task in tasks:
            task.result()


if __name__ == "__main__":
    main()
