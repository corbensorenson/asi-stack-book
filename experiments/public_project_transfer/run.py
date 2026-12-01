"""Compare ordinary upstream material with access to verified book passages."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib.util
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile
import argparse

HERE = Path(__file__).resolve().parent
BOOK = "https://corbensorenson.github.io/asi-stack-book/"
MODELS = ("gpt-6.2-sol", "gpt-6.1-terra")
ROUTES = [
    "agent/project-mining.json", "agent/project-mining/no-fit.json",
    "agent/passages/products/evidence-registry/dory-serving-depth/anchors/eligible-depth-policy.json",
    "agent/passages/products/evidence-registry/study-citation-retrieval/anchors/citation-certification-failures.json",
    "chapters/fast-generation-architectures.html#choose-a-generation-mode",
    "chapters/system-boundaries-and-authority.html#cross-owner-git",
]


def prepare_book(root, archive, receipt):
    spec = importlib.util.spec_from_file_location("reader", HERE.parent / "knowledge_graph_navigation/project-evidence-2026-11-29/read.py")
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    root.mkdir()
    manifest = {}
    with ZipFile(archive) as bundle:
        for index, url in enumerate(ROUTES):
            route, _, fragment = url.partition("#")
            body = bundle.read("site/" + route)
            live = subprocess.check_output(["curl","-fsSL","--retry","2","--max-time","30",
                                            BOOK+route+"?transfer="+receipt["revision"]])
            assert live == body, route
            digest = hashlib.sha256(body).hexdigest()
            if route in receipt["routes"]:
                assert receipt["routes"][route] == digest
            if fragment:
                page = reader.Page(fragment, BOOK + route)
                page.feed(body.decode())
                assert page.found
                body = ("".join(page.output)).encode()
            fname = f"source-{index}.txt"
            (root / fname).write_bytes(body)
            manifest[fname] = dict(url=BOOK+url, source_sha256=digest, delivered_sha256=hashlib.sha256(body).hexdigest())
    (root / "sources.json").write_text(json.dumps(manifest, indent=2))


def participant(work, sources, model, project, arm, brief):
    trial = work / f"{model}--{project}--{arm}"
    shutil.copytree(sources / project, trial)
    if arm == "book":
        shutil.copytree(work / "book", trial / "book")
    task = (brief + "\nUse the supplied upstream records and documentation. Optional book materials, when available, "
            "are in book/. Stay within this directory. Write analysis.py using only the Python standard library. "
            "It takes one data filename argument and prints one JSON object with the requested fields. Run it on data. "
            "Write recommendation.md with your observed decision, its limits and the next check. Keep network off.")
    command = [os.environ["CODEX_APP_RUNTIME_CLI_PATH"], "-a","never","--enable","skip_host_skill_discovery",
               "--enable","omit_skill_descriptions","--disable","skill_search","exec","--ephemeral",
               "--ignore-user-config","--skip-git-repo-check","-C",str(trial),"-s","workspace-write",
               "--model",model,"-c",'model_reasoning_effort="high"',"-c","mcp_servers={}",
               "-c","sandbox_workspace_write.network_access=false","--json",task]
    with (trial / "events.jsonl").open("wb") as output, (trial / "errors.txt").open("wb") as errors:
        try:
            status = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=output, stderr=errors, timeout=480).returncode
        except subprocess.TimeoutExpired:
            status = "timeout"
    (trial / "status.json").write_text(json.dumps(dict(project=project, model=model, arm=arm, exit=status))+"\n")
    print(model, project, arm, status, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("work", "sources", "archive", "receipt"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    work = args.work.resolve()
    work.mkdir()
    sources = args.sources.resolve()
    for project, files in json.loads((HERE / "inputs.json").read_text()).items():
        for name, row in files.items():
            assert hashlib.sha256((sources/project/name).read_bytes()).hexdigest() == row["sha256"]
    prepare_book(work/"book", args.archive, json.loads(args.receipt.read_text()))
    tasks = json.loads((HERE/"tasks.json").read_text())
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(participant,work,sources,m,p,a,tasks[p]) for m,p,a in product(MODELS,tasks,("ordinary","book"))]
        for future in futures:
            future.result()
