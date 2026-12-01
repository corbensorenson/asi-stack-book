"""Collect isolated sessions or replay the retained artifact diagnostics."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import itertools
import json
from pathlib import Path
import shutil
import sys
import zipfile

from check import score

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "decision_rule_transfer"))
from session import MODELS, run_trial
from study import capture, READER

REVISION = "6863bdeaf9bdcdd0f133734f8201b4e1d2ab9298"
START = "Start with python3 read.py agent/project-mining.json to identify the closest finding."
STOP = ("First ask what unresolved project decision another passage could change. If the "
        "project materials and observations decide it, cite those and stop. If a comparator, "
        "independent observation, or measurement boundary could distinguish explanations, "
        "name it and fetch the smallest relevant record. If the missing evidence belongs "
        "to the owner, specify what they need to decide and leave the conclusion open.")
BRIEFS = json.loads((HERE / "briefs.json").read_text())


def assignments():
    for project, model, arm in itertools.product(BRIEFS, MODELS, ("ordinary", "catalog", "stop")):
        yield dict(id=f"{project}-{model}-{arm}", project=project, model=model, arm=arm)


def prepare(work, row, snapshot):
    (work / "requirements.md").write_text(BRIEFS[row["project"]] + "\n")
    prompt = ("Read requirements.md. Write diagnostic.py using only the Python standard library. "
              "It takes the input JSON filename as its sole argument and prints the specified JSON. "
              "Actually probe the supplied artifacts. Write memo.md citing the deciding requirement "
              "or exact source, the competing explanations your diagnostic separates and what "
              "would still require the owner. Use only supplied materials. Do not modify inputs.")
    if row["arm"] != "ordinary":
        shutil.copyfile(READER, work / "read.py")
        shutil.copyfile(snapshot / "catalog.json", work / "catalog.json")
        (work / ".snapshot").write_text(str(snapshot.resolve()))
        prompt += (" An offline book reader supports python3 read.py --search WORDS or "
                   "python3 read.py URL. Use only read.py for book access. " +
                   (START if row["arm"] == "catalog" else STOP))
    return prompt


def collect(directory):
    snapshot = directory / "snapshot"
    capture(snapshot, REVISION)
    with zipfile.ZipFile(HERE / "book-slice.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for p in sorted(snapshot.rglob("*")):
            if p.is_file():
                archive.write(p, p.relative_to(snapshot))
    def launch(row):
        run_trial(directory / row["id"], row, lambda w, a: prepare(w, a, snapshot),
                  ("diagnostic.py", "memo.md"))
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(launch, assignments()))


def replay(directory):
    rows = []
    with zipfile.ZipFile(HERE / "book-slice.zip") as archive:
        receipt = json.loads(archive.read("snapshot.json"))
        for name, digest in receipt["routes"].items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == digest
    for assignment in assignments():
        folder = directory / assignment["id"]
        program = folder / "diagnostic.py"
        seen = {}
        log = folder / "opens.jsonl"
        for line in log.read_text().splitlines() if log.exists() else []:
            read = json.loads(line)
            seen[read["delivered_sha256"]] = read["delivered_bytes"]
        rows.append(dict(**assignment, cases=score(program, assignment["project"]),
                         distinct_book_bytes=sum(seen.values())))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("collect", "score"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.mode == "collect":
        args.directory.mkdir()
        collect(args.directory)
    else:
        print(json.dumps(replay(args.directory), indent=2))
