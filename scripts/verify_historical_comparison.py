"""Verify a published comparison offline with its original scoring code and evidence."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
HISTORY = ROOT / "experiments/publication_history"
STUDIES = Path("experiments/knowledge_graph_navigation")


def verify(name, record, bundle):
    revision = record["results_commit"]
    with tempfile.TemporaryDirectory() as temporary:
        target = Path(temporary)
        # Include sibling scorers and readers imported by the frozen comparison.
        archive = target / "inputs.tar"
        with archive.open("wb") as stream:
            subprocess.run(["git", "archive", revision, str(STUDIES)], cwd=ROOT, stdout=stream, check=True)
        with tarfile.open(archive) as contents:
            contents.extractall(target, filter="data")
        study = target / STUDIES / name
        receipt = json.loads((study / "retained/live-verification.json").read_text())
        if receipt["revision"] != record["site_commit"]:
            raise ValueError(f"{name}: wrong publication revision")
        for route, digest in receipt["routes"].items():
            if hashlib.sha256(bundle.read(digest)).hexdigest() != digest:
                raise ValueError(f"{name}: altered bytes for {route}")
        for scores, inputs in (("scores.json", "retained"), ("initial-scores.json", "initial"),
                               ("repeat-scores.json", "repeat")):
            expected = study / scores
            if expected.exists():
                result = subprocess.check_output([sys.executable, "score.py", inputs], cwd=study)
                if json.loads(result) != json.loads(expected.read_text()):
                    raise ValueError(f"{name}: {scores} failed to reproduce")
    print(f"Verified {name} at {revision[:12]} ({len(receipt['routes'])} published routes)")


def main():
    records = json.loads((HISTORY / "comparisons.json").read_text())
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("comparison", choices=["all", *records])
    parser.add_argument("--bundle", type=Path, default=HISTORY / "verified-routes.zip")
    args = parser.parse_args()
    with ZipFile(args.bundle) as bundle:
        for key, record in records.items():
            if args.comparison in ("all", key):
                verify(key, record, bundle)


if __name__ == "__main__":
    main()
