"""Compare three matched routes after verifying the direct public analyzer."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT.parent / "downstream-release-2026-11-29" / "retained"
BOOK = "https://corbensorenson.github.io/asi-stack-book/"
ROUTE = "products/evidence-registry/release-trace.py"
PANELS = ("datasets", "maps", "packages")
MODELS = ("gpt-6.2-sol", "gpt-6.1-terra")
ARMS = ("ordinary", "book", "direct")


def read(path):
    return json.loads(path.read_text())


def sha(body):
    return hashlib.sha256(body).hexdigest()


def fetch(path, revision):
    return subprocess.check_output(
        ["curl", "-fsSL", "--retry", "2", "--max-time", "25", BOOK+path+"?direct="+revision]
    )


def participant(root, manifest, model, panel, arm):
    base = root / f"{model}-{panel}-{arm}"
    base.mkdir()
    evidence = base / "_evidence"
    evidence.mkdir()
    ordinary = {name: entry["url"] for name, entry in manifest.items() if entry["scope"] == "ordinary"}
    previous = {name: entry["url"] for name, entry in manifest.items() if entry["scope"] in ("ordinary", "book")}
    menu = {"ordinary": ordinary, "book": previous, "direct": {"release-trace.py": BOOK+ROUTE}}[arm]
    for name in previous if arm == "direct" else menu:
        shutil.copy2(root / "sources" / name, evidence)
    if arm == "direct":
        shutil.copy2(root / "sources" / "release-trace.py", evidence)
        (base / "archive-menu.json").write_text(json.dumps(previous, indent=2)+"\n")
    (base / "source-menu.json").write_text(json.dumps(menu, indent=2)+"\n")
    shutil.copy2(ROOT / "sources.py", base)
    shutil.copy2(ROOT / "panels" / (panel+".md"), base / "brief.md")
    shutil.copy2(ROOT / "panels" / (panel+".jsonl"), base / "inputs.jsonl")
    cli = os.environ["CODEX_APP_RUNTIME_CLI_PATH"]
    settings = [
        "-a", "never", "exec", "--ephemeral", "--ignore-user-config", "--skip-git-repo-check",
        "-C", str(base.resolve()), "-s", "workspace-write", "--model", model,
        "-c", 'model_reasoning_effort="high"', "-c", 'mcp_servers={}', "--json",
    ]
    with (base/"events.jsonl").open("wb") as out, (base/"errors.txt").open("wb") as error:
        try:
            status = subprocess.run([cli, *settings, (ROOT/"task.md").read_text()],
                                    stdin=subprocess.DEVNULL, stdout=out, stderr=error, timeout=420).returncode
        except subprocess.TimeoutExpired:
            status = "timeout"
    (base / "status.json").write_text(json.dumps(dict(model=model, panel=panel, arm=arm, exit=status))+"\n")
    print(base.name, status, (base/"analysis.py").exists(), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("verified_live", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    verified = read(args.verified_live)
    revision = verified["revision"]
    assert verified["example_replay"] == "exact"
    assert verified["missing_arm_control"] == "rejected"
    assert json.loads(fetch("agent-index.json", revision))["source_commit"] == revision
    source = fetch(ROUTE, revision)
    assert sha(source) == verified["routes"][ROUTE]
    args.output.mkdir()
    shutil.copy2(args.verified_live, args.output / "live-verification.json")
    sources = args.output / "sources"
    shutil.copytree(PRIOR/"sources", sources)
    manifest = read(PRIOR/"source-manifest.json")
    for name, entry in manifest.items():
        assert sha((sources/name).read_bytes()) == entry["sha256"], name
    (sources / "release-trace.py").write_bytes(source)
    manifest["release-trace.py"] = dict(scope="direct", url=BOOK+ROUTE, sha256=sha(source), bytes=len(source))
    (args.output/"source-manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    jobs = list(itertools.product(MODELS, PANELS, ARMS))
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(lambda job: participant(args.output, manifest, *job), jobs))


if __name__ == "__main__":
    main()
