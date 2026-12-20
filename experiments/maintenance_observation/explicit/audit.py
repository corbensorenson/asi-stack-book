"""Recount the first explicit-operation intake. Needs Git history, never runs a job."""
import argparse
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from admit_p5_natural_task import canonical_bytes
from validate_p5_natural_task_admission import CUSTODY, RECEIPTS, live_custody

FREEZE = "8e22209382458d1396c66f0b004374bf59b3d248"
CASE = "p5-natural-1df5a081f8a319f7d723"
RAW = "0a2466c00ca03005513ed3cf503e7fd28779e5b808505e797d54b93d4b64b19f"


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=ROOT)


def blob(commit, name):
    return git("cat-file", "blob", f"{commit}:{name}")


def require(valid, message):
    if not valid:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def first_development(rows, previous, registered):
    """The round stops before considering any later request."""
    sealed = 0
    for row in rows:
        when = datetime.fromisoformat(row["admitted_at_utc"].replace("Z", "+00:00"))
        require(row["pre_custody_sha256"] == previous and registered <= when, "intake order")
        require(not row["natural_task_outcome_opened"] and not row["fault_outcome_opened"],
                "outcome already open")
        if row["assignment"] == "development":
            require(not row["heldout_content_redacted"], "no accessible brief")
            return row, sealed
        require(row["assignment"] == "heldout" and row["heldout_content_redacted"]
                and row["development_content"] is None, "redaction")
        sealed += 1
        previous, registered = row["post_custody_sha256"], when
    raise ValueError("no fresh development assignment")


def check_source(row, receipt):
    snapshot = row["source_snapshot"]
    commit = snapshot["commit"]
    git("merge-base", "--is-ancestor", FREEZE, commit)
    require(git("rev-parse", commit + "^{tree}").decode().strip() == snapshot["tree"], "tree")
    names = receipt["source_paths"]
    require(len(names) == len(set(names)) == snapshot["surface_count"], "inventory")
    surfaces = [dict(path=name, sha256=digest(blob(commit, name))) for name in names]
    require(digest(canonical_bytes(surfaces)) == snapshot["surfaces_sha256"], "source digest")
    require(digest(receipt["event"].encode()) == row["discovery_evidence_sha256"], "discovery")
    path = "docs/full_coverage_chapter_and_section_integration_2026_07_25.md"
    require(path.encode() in blob(commit, "docs/book_outline.md")
            and not git("ls-tree", commit, "--", path), "reported mismatch")
    return len(names)


def check_operator(folder, row, receipt):
    # Only open the development envelope in the operator-specified folder.
    path = folder / "candidate.json"
    require(not path.is_symlink() and path.stat().st_size <= 65536, "candidate file")
    raw = path.read_bytes()
    require(digest(raw) == RAW, "wrong envelope")
    candidate = json.loads(raw)
    event = folder / "event.txt"
    require(digest(canonical_bytes(candidate)) == row["candidate_sha256"]
            and not event.is_symlink() and event.read_bytes() == receipt["event"].encode()
            and candidate["discovered_at_utc"] == receipt["discovered_at_utc"]
            and all(candidate[k] == v for k, v in row["development_content"].items()),
            "operator binding")


def audit(folder=None):
    live_custody()  # Verifies full receipt inventory, allocation and redaction.
    path = HERE / "registration.json"
    raw = blob(FREEZE, path.relative_to(ROOT))
    require(raw == path.read_bytes(), "registration changed")
    design = json.loads(raw)
    require(git("rev-parse", FREEZE + "^").decode().strip() == design["baseline"], "parent")
    for name, expected in design["frozen_inputs"].items():
        require(digest(blob(FREEZE, name)) == expected, name)
        if ROOT / name != CUSTODY:
            require(digest((ROOT / name).read_bytes()) == expected, "changed input " + name)
    previous = design["frozen_inputs"][str(CUSTODY.relative_to(ROOT))]
    start = datetime.fromisoformat(git("show", "-s", "--format=%cI", FREEZE).decode().strip())
    rows = [json.loads(p.read_bytes()) for p in RECEIPTS]
    offset = next(i for i, r in enumerate(rows) if r["pre_custody_sha256"] == previous)
    row, sealed = first_development(rows[offset:], previous, start)
    require(row["task_id"] == CASE and row["assignment"] == "development", "case substitution")
    raw = (HERE / "discovery.json").read_bytes()
    require(digest(raw) == "f2d4ace3c5d4f889a12be40508a9c2a23d98a5e2c5528ad5b6e6c1b29c64992a",
            "changed discovery receipt")
    receipt = json.loads(raw)
    discovered = datetime.fromisoformat(receipt["discovered_at_utc"].replace("Z", "+00:00"))
    require(start <= discovered <= datetime.fromisoformat(row["admitted_at_utc"].replace("Z", "+00:00")),
            "discovery chronology")
    count = check_source(row, receipt)
    if folder is not None:
        check_operator(folder, row, receipt)
    order = [a for a in row["arm_execution_order"] if a in design["paired_order_from"]]
    require(sorted(order) == sorted(design["paired_order_from"]), "arm identity")
    # This is a recorded eligibility judgment on one pinned event. No action
    # parser, caller proxy or permission to substitute a later order.
    return dict(study=design["study"], task_id=CASE, source_files_verified=count,
                newly_sealed=sealed, new_development=1, caller_operation=None,
                disposition="missing_prior_caller_operation", allocated_order=order,
                allocated_fault=row["assigned_fault"], eligible_pairs=0, arm_attempts=0,
                refusals=None, interrupted_writes=None, recovery_per_request=None,
                recovery_per_interrupted_write=None, operator_minutes=None, costs=None,
                execution_authorized=False)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--operator-folder", type=Path)
    args = cli.parse_args()
    result = audit(args.operator_folder)
    require(result == json.loads((HERE / "intake.json").read_bytes()), "disposition changed")
    print(json.dumps(result, indent=2))
    if args.operator_folder:
        print("Development envelope matched.", file=sys.stderr)
