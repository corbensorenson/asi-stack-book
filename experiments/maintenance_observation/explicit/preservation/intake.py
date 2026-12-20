"""Read-only audit. Does not start either worker, issue a grant or consume an attempt."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from audit import (ROOT, CUSTODY, RECEIPTS, blob, canonical_bytes, digest,
                   first_development, git, live_custody, require)
from activity import summarize

CASE = "2b7b72465b39771edd0d328eada8446b974dfcde6932737a88d6efc5339076f9"
GRANT = "78f3d1edc1762a46a74f6de1bcd4ef4236ec43bcac2bf3f8a04cb3fb2d4737b2"
ORIGINAL = "c6477e4e4200679e10073d440d8439b388b8cfdcd21648932daf37f50e7f4a85"
START = "aeb6ca8cbb796435242c6accfae30bfedbdea2b5827592597cbb1f71e3542b3b"
DEPLOY = "2d3505738d2497834efb9f228a0127b01918a2ad"
OBSERVED = "2026-12-20T02:11:47.2008355Z"


def checked(path, expected):
    require(not path.is_symlink() and path.is_file() and path.stat().st_size < 65536, path.name)
    raw = path.read_bytes()
    require(digest(raw) == expected, "changed " + path.name)
    return raw


def source_and_order():
    live_custody()
    case = json.loads(checked(HERE / "case.json", CASE))
    old = json.loads(checked(HERE / "grant.json", ORIGINAL))
    grant = json.loads(checked(HERE / "controlled-grant.json", GRANT))
    require(all(grant[k] == v for k, v in old.items() if k != "after"), "scope change")
    for f in ("controlled-grant.json", "controlled.md", "partial-host.json"):
        path = HERE / f
        require(blob("d6c2f23a8", path.relative_to(ROOT)) == path.read_bytes(), "amendment")
    start = case["registered_at_commit"]
    path = HERE.parent / "next-intake.json"
    require(path.read_bytes() == blob(start, path.relative_to(ROOT)), "registration")
    design = json.loads(path.read_bytes())
    require(git("rev-parse", start + "^").decode().strip() == design["baseline"], "parent")
    for name, expected in design["frozen_inputs"].items():
        require(digest(blob(start, name)) == expected, name)
        if ROOT / name != CUSTODY:
            require(digest((ROOT / name).read_bytes()) == expected, name)
    previous = design["frozen_inputs"][str(CUSTODY.relative_to(ROOT))]
    registered = datetime.fromisoformat(git("show", "-s", "--format=%cI", start).decode().strip())
    rows = [json.loads(p.read_bytes()) for p in RECEIPTS]
    row, sealed = first_development(rows[design["prior_admissions"]:], previous, registered)
    require(sealed == 1 and row["task_id"] == case["case"] == grant["case"], "stop")
    receipt = list(RECEIPTS)[design["prior_admissions"] + sealed]
    require(receipt.read_bytes() == blob(case["received_at_commit"], receipt.relative_to(ROOT)), "receipt")
    snapshot = row["source_snapshot"]
    base = snapshot["commit"]
    for earlier, later in [(case["request_commit"], start), (start, DEPLOY), (DEPLOY, base),
                           (base, case["received_at_commit"])]:
        git("merge-base", "--is-ancestor", earlier, later)
    require(git("rev-parse", base + "^{tree}").decode().strip() == snapshot["tree"], "tree")
    surfaces = [dict(path=p, sha256=digest(blob(base, p))) for p in case["source_paths"]]
    require(len(surfaces) == snapshot["surface_count"]
            and digest(canonical_bytes(surfaces)) == snapshot["surfaces_sha256"], "source files")
    require(all(case["request_text"].encode() in blob(rev, case["request_source"])
                for rev in (case["request_commit"], start, DEPLOY, base)), "standing instruction")
    require(grant["object"] == case["target"] and not git("ls-tree", base, "--", case["target"]),
            "expected absent record")
    require(case["operator_files"]["event.txt"] == row["discovery_evidence_sha256"], "event")
    require(registered < datetime.fromisoformat(OBSERVED)
            < datetime.fromisoformat(case["discovered_at_utc"])
            <= datetime.fromisoformat(row["admitted_at_utc"])
            < datetime.fromisoformat(grant["recorded_utc"]), "chronology")
    require([a for a in row["arm_execution_order"] if a in grant["members"]] == grant["members"]
            and row["assigned_fault"] == "worker_crash_after_state_mutation_before_acknowledgement",
            "allocation")
    return case, row, grant


def verify_private(folder, case, row):
    require(not folder.is_symlink() and not folder.resolve().is_relative_to(ROOT), "external folder")
    raw = {name: checked(folder / name, sha) for name, sha in case["operator_files"].items()}
    candidate = json.loads(raw["candidate.json"])
    require(digest(canonical_bytes(candidate)) == row["candidate_sha256"]
            and all(candidate[k] == v for k, v in row["development_content"].items())
            and candidate["discovered_at_utc"] == case["discovered_at_utc"], "operator binding")
    entry = summarize([json.loads(line) for line in raw["entry"].splitlines()])
    require(entry["lane"] == "entry" and entry["event_sha256"] == digest(raw["event.txt"])
            and entry["closed"] and entry["active_ns"] is None, "entry coverage")
    provider = json.loads(raw["provider.json"])
    require(provider["run"] == case["event_run"] and provider["source"] == DEPLOY
            and provider["jobs"][1]["lines"][-1].startswith(OBSERVED + " "), "provider")
    return provider


def day_report(directory):
    checked(directory / "start.json", START)
    report = json.loads(subprocess.check_output(
        [sys.executable, "-B", HERE.parents[1] / "window.py", "report", directory], cwd=ROOT))
    if report["disposition"] == "passed":
        require(report["matched"] == len(report["samples"]) == 20
                and {(r["arm"], r["target"]) for r in report["samples"]} ==
                {(i, t) for i in range(5) for t in (0, 300, 1800, 86400)}, "window coverage")
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--operator-folder", type=Path)
    cli.add_argument("--observer", type=Path)
    args = cli.parse_args()
    case, row, grant = source_and_order()
    if args.operator_folder:
        verify_private(args.operator_folder, case, row)
    day = day_report(args.observer) if args.observer else {}
    print(json.dumps(dict(case=case["case"], operation=case["operation"], source_files=len(case["source_paths"]),
                          members=grant["members"], fault=row["assigned_fault"],
                          private_checked=bool(args.operator_folder), operator_minutes=None,
                          grant_expired=datetime.now(timezone.utc) >= datetime.fromisoformat(grant["expires_exclusive_utc"]),
                          host=day.get("disposition"), matched=day.get("matched")), indent=2))
