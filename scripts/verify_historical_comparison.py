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
DORY_POLICY = "agent/passages/products/evidence-registry/dory-serving-depth/anchors/eligible-depth-policy.json"


def verify_dory_rows(packet, revision):
    columns = ["workload", "depth", "accepted", "attempted", "p95_seconds",
               "peak_reserved_kv_mib", "seconds_per_accepted"]
    original = json.loads(subprocess.check_output(
        ["git", "show", f"{revision}:experiments/dory_serving_depth/results.json"], cwd=ROOT))
    expected = [[row[column] for column in columns] for row in original["summary"]]
    checkpoint = packet["fixed_checkpoint"]
    if checkpoint["columns"] != columns or checkpoint["rows"] != expected:
        raise ValueError(f"Dory measurement differs from the retained run at {revision}")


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
            body = bundle.read(digest)
            if hashlib.sha256(body).hexdigest() != digest:
                raise ValueError(f"{name}: altered bytes for {route}")
            if route == DORY_POLICY:
                verify_dory_rows(json.loads(body), record["site_commit"])
        replayed = 0
        for scores, inputs in (("scores.json", "retained"), ("initial-scores.json", "initial"),
                               ("repeat-scores.json", "repeat")):
            expected = study / scores
            if expected.exists():
                result = subprocess.check_output([sys.executable, "score.py", inputs], cwd=study)
                if json.loads(result) != json.loads(expected.read_text()):
                    raise ValueError(f"{name}: {scores} failed to reproduce")
                replayed += 1
        if replayed == 0:
            raise ValueError(f"{name}: missing original score file")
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
