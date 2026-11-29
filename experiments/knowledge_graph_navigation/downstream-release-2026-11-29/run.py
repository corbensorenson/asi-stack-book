"""Dispatch matched readers after verifying and freezing public source bytes."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
BOOK = "https://corbensorenson.github.io/asi-stack-book/"
GITHUB = "https://github.com/corbensorenson/asi-stack-book/blob/"
EVIDENCE_REVISION = "d76c98b0103f356b1e57960dd51b54fa3e7d683d"
DATA = "experiments/matched_publication_boundary/crossover/"
REGISTRY = "products/evidence-registry/"
STUDY = REGISTRY + "study-matched-release.html"
FINDING = "agent/findings/shared-release-observations.json"
PANELS = ("inventory", "catalog", "docs")
ARMS = ("ordinary", "book")
MODELS = ("gpt-6.2-sol", "gpt-6.1-terra")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fetch(url):
    return subprocess.check_output(["curl", "--fail", "--silent", "--show-error",
                                    "--location", "--max-time", "30", url])


def archive_members(verification, archive):
    sources = {}
    final_path = "release-crossover-replay.zip"
    with ZipFile(archive) as package:
        assert set(package.namelist()) >= {
            DATA+name for name in ("protocol.md", "analysis.json", "trace-guide.md", "analyze.py")
        }
        for name, scope in (("protocol.md", "ordinary"), ("analysis.json", "ordinary"),
                            ("trace-guide.md", "book"), ("analyze.py", "book")):
            body = package.read(DATA+name)
            canonical = GITHUB + EVIDENCE_REVISION + "/" + DATA + name
            raw = canonical.replace("github.com", "raw.githubusercontent.com").replace("/blob/", "/")
            if fetch(raw) != body:
                raise ValueError(f"published source and downloaded kit disagree for {name}")
            sources[name] = (scope, canonical, body)
    assert verification["routes"][REGISTRY+final_path] == sha(archive.read_bytes())
    return sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("verified_live", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    verification = json.loads(args.verified_live.read_text())
    assert verification["downloaded_kit_replay"] == "exact"
    query = "?downstream=" + verification["revision"]
    assert verification["revision"] == json.loads(fetch(BOOK+"agent-index.json"+query))["source_commit"]
    args.output.mkdir()
    shutil.copy2(args.verified_live, args.output / "live-verification.json")
    package = args.output / "release-crossover-replay.zip"
    package.write_bytes(fetch(BOOK + REGISTRY + package.name + query))
    sources = archive_members(verification, package)
    finding = fetch(BOOK+FINDING+query)
    assert sha(finding) == verification["routes"][FINDING]
    sources["finding.json"] = ("book", BOOK+FINDING, finding)
    for ref in json.loads(finding)["evidence"]:
        if ref["id"] in {"evidence_passage:release-crossover-decision", "evidence_passage:compare-your-release-trace"}:
            path = ref["section_url"].removeprefix(BOOK)
            body = fetch(ref["section_url"]+query)
            assert sha(body) == verification["routes"][path]
            sources[path.rsplit("/", 1)[-1]] = ("book", ref["url"], body)

    bundles = args.output / "sources"
    bundles.mkdir()
    for name, (_, _, body) in sources.items():
        (bundles / name).write_bytes(body)
    manifest = {name: dict(scope=scope, url=url, sha256=sha(body), bytes=len(body))
                for name,(scope,url,body) in sources.items()}
    (args.output / "source-manifest.json").write_text(json.dumps(manifest, indent=2)+"\n")
    package.unlink()
    jobs = [(model, panel, arm) for model in MODELS for panel in PANELS for arm in ARMS]

    def participant(job):
        model, panel, arm = job
        base = args.output / f"{model}-{panel}-{arm}"
        base.mkdir()
        (base / "_evidence").mkdir()
        permitted = {name: url for name,(scope,url,_) in sources.items() if scope in ("ordinary", arm)}
        (base / "source-menu.json").write_text(json.dumps(permitted, indent=2)+"\n")
        for name in permitted:
            shutil.copy2(bundles / name, base / "_evidence" / name)
        shutil.copy2(ROOT / "sources.py", base)
        shutil.copy2(ROOT / "panels" / (panel+".md"), base / "brief.md")
        shutil.copy2(ROOT / "panels" / (panel+".jsonl"), base / "inputs.jsonl")
        prompt = (ROOT / "task.md").read_text()
        cli = os.environ["CODEX_APP_RUNTIME_CLI_PATH"]
        settings = [
            "-a", "never", "exec", "--ephemeral", "--ignore-user-config", "--skip-git-repo-check",
            "-C", str(base.resolve()), "-s", "workspace-write", "--model", model,
            "-c", 'model_reasoning_effort="high"', "-c", 'mcp_servers={}', "--json",
        ]
        with (base / "events.jsonl").open("wb") as out, (base / "errors.txt").open("wb") as error:
            try:
                process = subprocess.run([cli, *settings, prompt], stdin=subprocess.DEVNULL,
                                         stdout=out, stderr=error, timeout=420)
                status = process.returncode
            except subprocess.TimeoutExpired:
                status = "timeout"
        (base / "status.json").write_text(json.dumps(dict(model=model, panel=panel, arm=arm, exit=status))+"\n")
        print(base.name, status, (base / "analysis.py").exists(), flush=True)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(participant, jobs))


if __name__ == "__main__":
    main()
