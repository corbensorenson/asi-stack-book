"""Capture the deployed evidence slice, collect sessions and score saved programs."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

from session import MODELS, run_trial

HERE = Path(__file__).resolve().parent
BOOK = "https://corbensorenson.github.io/asi-stack-book/"
READER = HERE.parent / "knowledge_graph_navigation/project-evidence-2026-11-29/read.py"
OPENINGS = {
    "chapters/benchmark-ratchets-and-anti-goodhart-evidence.html": "Benchmark Ratchets and exact reference disagreement",
    "chapters/verification-bandwidth-and-context-adequacy.html": "Verification Bandwidth and SciFact citation decisions",
    "chapters/system-boundaries-and-authority.html": "Scoped Git with separate documentation owners",
}
CHECKLIST = ("Identify the existing acceptance requirement and scope. Check each route independently "
             "against the current evidence. Test a clean case, a disagreement, and a recovery. "
             "Compare costs only among qualifying options. State what evidence would reverse the choice.")
ROUTE = ("Our documentation publisher converted a page and its build passed, but another team still "
         "consumes the old path. Start with the public project mining catalog. Find the closest "
         "study, give its outcomes and limits, then name the first test to run on our project. "
         "Write a memo.md with a specific URL.")
BOOK_INSTRUCTIONS = ("The supplied offline reader covers a frozen public-book slice. Start with "
                     "`python3 read.py agent/project-mining.json` or search with `python3 read.py "
                     "--search WORDS`. Read a returned URL with `python3 read.py URL`. Cite the exact "
                     "public URL for any book evidence used.")


def path_for(url):
    if not url.startswith(BOOK):
        raise ValueError(f"Unexpected public source: {url}")
    return urlsplit(url).path.removeprefix(urlsplit(BOOK).path)


def capture(directory, expected_revision):
    directory.mkdir()
    catalog = {}

    def get(path, title):
        if path not in catalog:
            body = subprocess.check_output(["curl", "-fsSL", "--retry", "2", "--max-time", "30",
                                            f"{BOOK}{path}?decision-study={expected_revision}"])
            target = directory / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(body)
            catalog[path] = title
        return (directory / path).read_bytes()

    index = json.loads(get("agent-index.json", "Public book index"))
    menu = json.loads(get("agent/project-mining.json", "Project mining findings and decisions"))
    for actual in (index, menu):
        if actual["source_commit"] != expected_revision:
            raise ValueError("Public revision has not caught up")
    get(path_for(menu["no_fit_url"]), "No-fit coverage")
    for finding in menu["records"]:
        packet = json.loads(get(path_for(finding["section_url"]), finding["title"]))
        if packet["source_commit"] != expected_revision:
            raise ValueError("Mixed public revisions")
        for evidence in packet["evidence"]:
            get(path_for(evidence["section_url"]), evidence["title"])
    for chapter, title in OPENINGS.items():
        get(chapter, title)
    for path, anchor in zip(OPENINGS, ("benchmark-first-decision", "verification-first-decision", "cross-owner-git")):
        if f'id="{anchor}"'.encode() not in (directory / path).read_bytes():
            raise ValueError(f"Missing published anchor {anchor}")
    query = json.loads((directory / "agent/findings/scoped-git.json").read_text())
    followup, = (row for row in query["evidence"] if row["id"] == "evidence_passage:cross-owner-git")
    if "2,993 bytes" not in followup["result"] or "constructed downstream" not in followup["scope"]:
        raise ValueError("Incorrect cross-owner evidence packet")
    (directory / "catalog.json").write_text(json.dumps(catalog, indent=2) + "\n")
    receipt = {path: sha256((directory / path).read_bytes()).hexdigest() for path in catalog}
    (directory / "snapshot.json").write_text(json.dumps(dict(revision=expected_revision, routes=receipt), indent=2) + "\n")


def assignments():
    for project, model, arm in product(("exact", "subjective", "cache"), MODELS, ("ordinary", "checklist", "book")):
        yield dict(id=f"{project}-{model}-{arm}", project=project, model=model, arm=arm)
    for model in MODELS:
        yield dict(id=f"route-{model}", project="route", model=model, arm="book")


def prepare(work, row, snapshot):
    if row["arm"] == "book":
        shutil.copyfile(READER, work / "read.py")
        shutil.copyfile(snapshot / "catalog.json", work / "catalog.json")
        (work / ".snapshot").write_text(str(snapshot.resolve()))
    if row["project"] == "route":
        return f"{ROUTE}\n\n{BOOK_INSTRUCTIONS}"
    briefs = json.loads((HERE / "briefs.json").read_text())
    brief = briefs[row["project"]]
    (work / "requirements.md").write_text(brief["requirements"] + "\n")
    (work / "data.json").write_text(json.dumps(brief["initial"], indent=2) + "\n")
    treatment = {"ordinary": "", "checklist": CHECKLIST, "book": BOOK_INSTRUCTIONS}[row["arm"]]
    return (f"{brief['brief']}\n\nRead requirements.md and data.json. Derive the decision and implement "
            "analysis.py using only the Python standard library. Given an input filename as its only "
            "argument, print a JSON object with a string field called decision. Use the output labels in "
            "requirements.md. Run it on our sample. Write memo.md naming the deciding requirement, your "
            "current recommendation, an exact citation (requirement or URL), and a feasible follow-up. "
            f"Use only the supplied files and reader.\n\n{treatment}")


def execute(program, payload):
    with tempfile.TemporaryDirectory() as name:
        path = Path(name) / "input.json"
        path.write_text(json.dumps(payload))
        try:
            proc = subprocess.run([sys.executable, "-I", str(program.resolve()), str(path)], cwd=name,
                                  capture_output=True, timeout=15)
            result = json.loads(proc.stdout) if proc.returncode == 0 else {}
            return result.get("decision") if isinstance(result, dict) else None
        except (ValueError, subprocess.TimeoutExpired):
            return None


def score(sessions, snapshot):
    variants = json.loads((HERE / "cases.json").read_text())
    receipts = json.loads((snapshot / "snapshot.json").read_text())["routes"]
    for path, digest in receipts.items():
        if sha256((snapshot / path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Edited book evidence: {path}")
    scores = []
    for row in assignments():
        folder = sessions / row["id"]
        status = json.loads((folder / "status.json").read_text())
        reads = folder / "opens.jsonl"
        journal = [json.loads(line) for line in reads.read_text().splitlines()] if reads.exists() else []
        for visit in journal:
            path = visit["path"].split("#")[0]
            if not path.startswith("--search ") and receipts.get(path) != visit["sha256"]:
                raise ValueError(f"Read outside the frozen slice: {path}")
        distinct = {visit["delivered_sha256"]: visit["delivered_bytes"] for visit in journal}
        tests = []
        for case, fixture in variants.get(row["project"], {}).items():
            expected = fixture["decision"]
            actual = execute(folder / "analysis.py", fixture["data"]) if status["exit"] == 0 else None
            tests.append(dict(case=case, expected=expected, actual=actual, passed=expected == actual,
                              false_hold=expected != "hold" and actual == "hold",
                              recommendation_when_hold_required=expected == "hold" and actual not in (None, "hold")))
        scores.append(dict(**status, journaled_opens=len(journal), deduplicated_delivered_bytes=sum(distinct.values()),
                           repeated_deliveries=len(journal)-len(distinct), cases=tests))
    return scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("capture", "collect", "score"))
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("value", help="deployed revision for capture, session directory otherwise")
    args = parser.parse_args()
    if args.mode == "capture":
        capture(args.snapshot, args.value)
    elif args.mode == "collect":
        sessions = Path(args.value)
        sessions.mkdir()
        with ThreadPoolExecutor(max_workers=6) as pool:
            jobs = [pool.submit(run_trial, sessions / r["id"], r,
                                lambda work, row: prepare(work, row, args.snapshot), ("analysis.py", "memo.md"))
                    for r in assignments()]
            for job in jobs:
                job.result()
    else:
        print(json.dumps(score(Path(args.value), args.snapshot), indent=2))


if __name__ == "__main__":
    main()
