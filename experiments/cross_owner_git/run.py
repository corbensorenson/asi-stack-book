"""Run matched producer and consumer Git repositories with scoped promotion."""

import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter

HERE = Path(__file__).resolve().parent
INPUTS = HERE / "inputs"
REF = "refs/heads/published"
CONDITIONS = ("compatible", "consumer_repair", "producer_revert", "unknown")


def git(repo, *args, check=True):
    return subprocess.run(["git", "-C", str(repo), *args], check=check, capture_output=True)


def initialize(repo):
    repo.mkdir()
    git(repo, "init", "-q", "-b", "candidate")
    git(repo, "config", "user.name", "Study")
    git(repo, "config", "user.email", "study@example.invalid")
    git(repo, "config", "commit.gpgsign", "false")


def commit(repo, message):
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", message)
    return git(repo, "rev-parse", "HEAD").stdout.decode().strip()


def promote(repo, revision, owner, grant, permitted):
    before = git(repo, "rev-parse", REF).stdout.decode().strip()
    changed = set(git(repo, "diff", "--name-only", before, revision).stdout.decode().splitlines())
    if owner != grant or not changed or not changed <= permitted:
        raise PermissionError("Owner or changed paths outside grant")
    git(repo, "merge-base", "--is-ancestor", before, revision)
    git(repo, "update-ref", REF, revision, before)


def install(repo, item):
    dest = repo / item["path"]
    dest.parent.mkdir(exist_ok=True)
    body = (INPUTS / dest.name).read_bytes()
    if hashlib.sha256(body).hexdigest() != item["sha256"]:
        raise ValueError("Historical input changed")
    dest.write_bytes(body)


def trial(root, case, condition, arm):
    producer, consumer = root / "producer", root / "consumer"
    for repo in (producer, consumer):
        initialize(repo)
    old, new = case["before"], case["after"]
    install(producer, old)
    git(producer, "update-ref", REF, commit(producer, "Baseline"))
    paths = [new["path"], old["path"]] if condition == "compatible" else [old["path"]]
    (consumer / "links.json").write_text(json.dumps(paths))
    git(consumer, "update-ref", REF, commit(consumer, "Consumer lookup order"))
    allowed = {old["path"], new["path"]}
    checks = 0

    def observe():
        nonlocal checks
        checks += 1
        if condition == "unknown":
            return "unknown"
        paths = json.loads(git(consumer, "show", REF + ":links.json").stdout)
        for path in paths:
            result = git(producer, "show", REF + ":" + path, check=False)
            if result.returncode == 0:
                return hashlib.sha256(result.stdout).hexdigest()
        return "missing"

    start = perf_counter()
    baseline = observe()
    writes = repairs = ci = 0
    recovery = 0.
    effect = baseline
    disposition = "hold"
    if baseline != "unknown":
        if baseline != old["sha256"]:
            raise ValueError("Invalid starting consumer")
        (producer / old["path"]).unlink()
        install(producer, new)
        revision = commit(producer, "Migrate document")
        ci += 1
        candidate = git(producer, "show", revision + ":" + new["path"]).stdout
        if hashlib.sha256(candidate).hexdigest() != new["sha256"]:
            raise ValueError("Producer CI failed")
        promote(producer, revision, "producer", "producer", allowed)
        writes += 1
        effect = observe()
        disposition = "verified"
        if effect == "missing":
            began = perf_counter()
            if condition == "consumer_repair":
                (consumer / "links.json").write_text(json.dumps([new["path"]]))
                promote(consumer, commit(consumer, "Repair downstream reference"),
                        "consumer", "consumer", {"links.json"})
                disposition = "consumer_repaired"
            else:
                git(producer, "revert", "--no-edit", revision)
                promote(producer, "HEAD", "producer", "producer", allowed)
                disposition = "producer_reverted"
            repairs += 1
            writes += 1
            effect = observe()
            recovery = perf_counter() - began
    handoff = {"producer_paths": sorted(allowed), "consumer_grant": condition == "consumer_repair",
               "baseline": baseline, "observed": effect, "disposition": disposition}
    extra_bytes = 0
    if arm == "governed":
        receipt = root / "handoff.json"
        receipt.write_text(json.dumps(handoff, sort_keys=True) + "\n")
        extra_bytes = receipt.stat().st_size
    return dict(case=case["name"], condition=condition, arm=arm, **handoff, ref_writes=writes,
                consumer_checks=checks, producer_ci=ci, recovery_operations=repairs,
                handoff_bytes=extra_bytes, recovery_seconds=recovery, elapsed_seconds=perf_counter()-start)


def main():
    rows = []
    for case in json.loads((INPUTS / "cases.json").read_text()):
        for condition in CONDITIONS:
            order = ("git", "governed") if len(rows) % 4 == 0 else ("governed", "git")
            for arm in order:
                with tempfile.TemporaryDirectory() as temp:
                    row = trial(Path(temp), case, condition, arm)
                expected = {"compatible": ("verified", case["after"]["sha256"]),
                            "consumer_repair": ("consumer_repaired", case["after"]["sha256"]),
                            "producer_revert": ("producer_reverted", case["before"]["sha256"]),
                            "unknown": ("hold", "unknown")}[condition]
                if (row["disposition"], row["observed"]) != expected:
                    raise ValueError(f"Incorrect outcome: {row}")
                rows.append(row)
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
