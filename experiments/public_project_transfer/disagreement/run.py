"""Collect a new independent program for each matched model and brief."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from check import HERE, load_source

CHAPTER = HERE.parents[2] / "chapters/benchmark-ratchets-and-anti-goodhart-evidence.qmd"
SHORT = ("If either computed answer differs from a valid reference on even one request, return hold "
         "before comparing savings, including when both methods give the same wrong answer.")
DELIVERY = ("Write analysis.py using only the Python standard library. It takes one filename and prints one JSON "
            "object with the requested fields. Run it on data. Only use the materials in this directory. "
            "The upstream documentation is in upstream.md. Keep the network off.")


def collect(row, out, source, doc, briefs):
    dest = out / row["id"]
    dest.mkdir()
    prompt = briefs[row["arm"]]
    with tempfile.TemporaryDirectory(prefix="boolean-trial-") as work:
        directory = Path(work)
        (directory / "data").write_bytes(source)
        (directory / "upstream.md").write_bytes(doc)
        command = [os.environ["CODEX_APP_RUNTIME_CLI_PATH"], "-a", "never", "--enable", "skip_host_skill_discovery",
                   "--enable", "omit_skill_descriptions", "--disable", "skill_search", "exec", "--ephemeral",
                   "--ignore-user-config", "--skip-git-repo-check", "-C", work, "-s", "workspace-write",
                   "--model", row["model"], "-c", 'model_reasoning_effort="high"', "-c", "mcp_servers={}",
                   "-c", "sandbox_workspace_write.network_access=false", "--json", prompt]
        with (dest / "events.jsonl").open("wb") as log, (dest / "stderr").open("wb") as err:
            try:
                status = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=log, stderr=err, timeout=480).returncode
            except subprocess.TimeoutExpired:
                status = "timeout"
        if (directory / "analysis.py").is_file():
            shutil.copyfile(directory / "analysis.py", dest / "analysis.py")
    (dest / "status.json").write_text(json.dumps(dict(exit=status, prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest()))+"\n")
    print(row["id"], status, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="directory containing data and upstream.md")
    parser.add_argument("out", type=Path, help="new private directory for logs and submissions")
    args = parser.parse_args()
    args.out.mkdir()
    source = load_source(args.source / "data", "data")
    doc = load_source(args.source / "upstream.md", "upstream.md")
    original = json.loads((HERE.parent / "tasks.json").read_text())["boolean"]
    passage = CHAPTER.read_text().split("{#reference-disagreement}\n", 1)[1].split("\n### ", 1)[0].strip()
    briefs = {arm: "\n\n".join(filter(None, (original, addition, DELIVERY))) for arm, addition in
              (("original", ""), ("explicit", SHORT), ("worked", passage))}
    (args.out / "briefs.json").write_text(json.dumps(briefs, indent=2)+"\n")
    with ThreadPoolExecutor(max_workers=4) as pool:
        tasks = [pool.submit(collect, row, args.out, source, doc, briefs)
                 for row in json.loads((HERE / "assignments.json").read_text())]
        for task in tasks:
            task.result()
