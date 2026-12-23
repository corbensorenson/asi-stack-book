"""Replay reviewed kits on macOS from a local release and a pinned SyGuS cache.

No network acquisition, model training or access to an operator profile. Stop
if the catalogue changes. Review new programs before accepting new digests.
The sandbox here is for the reviewed exercises, not arbitrary untrusted code.
"""

import csv
from hashlib import sha256
import json
from pathlib import Path
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile

# Pair each reviewed download set with its own agent snapshot.
# The 71 payload records are identical. The book revision and delivery metadata differ.
SNAPSHOTS = {
    "d490fc7cde138e5737e7d98011c4909bd432de5034b07dbec155631dcefca64a":
        "4cd078751f6ac46a0f1f9b18009aabe60e00eab9e064f677563670bc0a4186a8",
    "761c81ba77111ebbdef0e31f43254fb21ac8dcc1095edda33b8f36c1d66434ff":
        "303b8b5e5993bb4ccff7ef47fae6f97cf16b6deb418e863da22352ec9d252386",
}

POLICY = """(version 1)
(allow default)
(deny network*)
(deny file-read* (subpath "/Users") (subpath "/Volumes") (subpath "/private/var/folders") (subpath "/private/tmp"))
(allow file-read* (subpath (param "LAB")))
(deny file-write*)
(allow file-write* (subpath (param "LAB")) (literal "/dev/null"))
(allow file-read-metadata (literal "/private/tmp"))
"""
# Command and optional saved stdout to match. Entries run in order in a fresh folder.
STEPS = {
    "experiments/compression/compression.zip": [
        ("-B score.py", None),
        ("-B recount.py", None),
        ("-B test_study.py", None),
    ],
    "experiments/course_lab/course-lab-v1.zip": [("-ISB check.py", None)],
    "experiments/intelligence_development/acquisition.zip": [
        ("-ISB check_acquisition.py", None)
    ],
    "experiments/intelligence_development/discovery.zip": [
        ("-ISB check_discovery.py", None)
    ],
    "experiments/intelligence_development/oversight.zip": [
        ("-ISB check_oversight.py", None)
    ],
    "experiments/intelligence_development/oversight_v2.zip": [
        ("-ISB check_oversight_v2.py", None)
    ],
    "experiments/intelligence_development/practice.zip": [("-ISB replay.py", None)],
    "experiments/intelligence_development/transfer.zip": [
        ("-ISB check_transfer.py", None)
    ],
    "experiments/last_shift/desk.zip": [
        ("-ISB practice_desk.py starter.json", None),
        ("-ISB paid_question.py --all", None),
    ],
    "experiments/last_shift/last_shift.zip": [
        ("-ISB run.py --suite practice --out practice", None),
        ("-ISB check.py practice", None),
    ],
    "experiments/maintenance_observation/replay.zip": [("-ISB compare.py", None)],
    "experiments/review_capacity/replay.zip": [("-ISB study.py", None)],
    "experiments/review_study/review-study.zip": [
        ("-B score.py", None),
        ("-B test_study.py", None),
    ],
    "products/evidence-registry/asi-stack-reader.zip": [
        ("-ISB scripts/read_book.py --base BASE --find booking-key --brief", None)
    ],
    "products/evidence-registry/atlas-estimator-example.zip": [
        (
            "experiments/atlas_public_estimator/estimate.py",
            "experiments/atlas_public_estimator/result.json",
        )
    ],
    "products/evidence-registry/dory-serving-depth-replay.zip": [
        ("experiments/dory_serving_depth/audit.py", None)
    ],
    "products/evidence-registry/fresh-citation-retrieval-replay.zip": [
        (
            "experiments/scifact_retrieval_followup/score.py",
            "experiments/scifact_retrieval_followup/results.json",
        )
    ],
    "products/evidence-registry/instrument-audit-replay.zip": [
        ("replay.py verifier-floor-cache", None),
        ("replay.py receiver-effect-audit", None),
        ("replay.py transfer-scheduler-audit", None),
    ],
    "products/evidence-registry/paired-release-observers-replay.zip": [
        (
            "experiments/matched_publication_boundary/score.py",
            "experiments/matched_publication_boundary/results.json",
        )
    ],
    "products/evidence-registry/receiver-availability-replay.zip": [
        ("replay.py receiver-availability", None)
    ],
    "products/evidence-registry/release-crossover-replay.zip": [
        (
            "experiments/matched_publication_boundary/crossover/audit.py",
            "experiments/matched_publication_boundary/crossover/analysis.json",
        )
    ],
    "products/evidence-registry/release-multi-caller-replay.zip": [
        (
            "experiments/matched_publication_boundary/multi_caller/run.py",
            "experiments/matched_publication_boundary/multi_caller/results.json",
        )
    ],
    "products/evidence-registry/reserved-revision-retrieval-replay.zip": [
        (
            "experiments/knowledge_graph_navigation/revision-retrieval/run.cjs",
            "experiments/knowledge_graph_navigation/revision-retrieval/results.json",
        )
    ],
    "products/evidence-registry/scifact-release-replay.zip": [
        (
            "experiments/scifact_citation_check/score.py replay",
            "experiments/scifact_citation_check/results.json",
        )
    ],
    "products/evidence-registry/scoped-git-replay.zip": [
        ("replay.py git-retrospective", None)
    ],
    "products/evidence-registry/sygus-external-transfer-replay.zip": [
        (
            "experiments/sygus_forward_transfer/verify.py inputs",
            "experiments/sygus_forward_transfer/families.json",
        )
    ],
    "products/evidence-registry/three-paper-selection-replay.zip": [
        (
            "experiments/scifact_three_papers/score.py",
            "experiments/scifact_three_papers/results.json",
        )
    ],
    "products/evidence-registry/verification-arrivals-replay.zip": [
        (
            "experiments/verification_bandwidth_capacity/arrival-study/run.py",
            "experiments/verification_bandwidth_capacity/arrival-study/results.json",
        )
    ],
    "products/evidence-registry/verifier-replay.zip": [
        (
            "scripts/compare_verifier_replacements.py",
            "experiments/verifier_replacement_comparison/results/2026-11-20-local.json",
        ),
        (
            "experiments/verifier_replacement_comparison/fallback_expiry_extension.py",
            None,
        ),
    ],
}


def require(test, reason):
    if not test:
        raise ValueError(reason)


def digest(data):
    return sha256(data).hexdigest()


def run(lab, cwd, args):
    env = dict(
        HOME=str(lab),
        TMPDIR=str(lab),
        PATH="/opt/homebrew/bin:/usr/bin:/bin",
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONNOUSERSITE="1",
        LC_ALL="C",
    )
    return subprocess.run(
        ["/usr/bin/sandbox-exec", "-D", "LAB=" + str(lab), "-p", POLICY, *args],
        cwd=cwd,
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=120,
    )


def read_zip(file, lab):
    with zipfile.ZipFile(file) as z:
        require(
            len(set(z.namelist())) == len(z.namelist()) and z.testzip() is None,
            "Bad ZIP",
        )
        for info in z.infolist():
            path = Path(info.filename)
            require(
                not stat.S_ISLNK(info.external_attr >> 16)
                and not path.is_absolute()
                and ".." not in path.parts,
                "Unexpected archive path",
            )
        z.extractall(lab)
        for entry in z.infolist():
            if not entry.is_dir():
                require(
                    (lab / entry.filename).read_bytes() == z.read(entry),
                    "Different extracted bytes",
                )


def prepare(rel, lab, site, cache, index_hash):
    if rel.endswith("/course-lab-v1.zip"):
        return lab / "course-lab-v1"
    if rel.endswith("/asi-stack-reader.zip"):
        offline = lab / "offline"
        offline.mkdir()
        index = (site / "agent-index.json").read_bytes()
        require(digest(index) == index_hash, "Unexpected offline snapshot")
        (offline / "agent-index.json").write_bytes(index)
        shutil.copytree(site / "agent", offline / "agent", symlinks=True)
        require(
            not any(f.is_symlink() for f in offline.rglob("*")),
            "Unexpected link in snapshot",
        )
        return lab / "asi-stack-reader"
    if rel.endswith("/sygus-external-transfer-replay.zip"):
        files = json.loads(
            (lab / "experiments/sygus_forward_transfer/inputs.json").read_bytes()
        )["files"]
        (lab / "inputs").mkdir()
        for row in files:
            name = Path(row["path"]).name
            data = (cache / name).read_bytes()
            require(digest(data) == row["sha256"], "Incorrect SyGuS input " + name)
            (lab / "inputs" / name).write_bytes(data)
    return lab


def replay(site, cache, report):
    require(
        sys.platform == "darwin" and sys.version_info[:2] == (3, 12),
        "Use macOS and Python 3.12",
    )
    python = sys.executable
    require(
        not python.startswith("/Users/"),
        "Use the system-wide Python.org framework interpreter",
    )
    node = shutil.which("node")
    require(node and shutil.which("z3"), "Install Node and Z3 before the offline check")
    raw = (site / "explore/downloads.json").read_bytes()
    index_hash = SNAPSHOTS.get(digest(raw))
    if index_hash is None:
        # A later CI-only stamp is accepted only if reverting those three
        # identifiers reproduces both reviewed files byte for byte.
        previous = b"a2bf992f9610d580439da106667181c9b23b30f9"
        snapshot = b"f8418ee26129f99b6e48afc04ca36981338a2140421ba56df3c86965008be57e"
        index = (site / "agent-index.json").read_bytes()
        parsed = json.loads(index)
        book = parsed["source_commit"].encode()
        current = parsed["snapshot_id"].encode()
        require(len(book)==40 and len(current)==64 and not set(book+current)-set(b"0123456789abcdef"),
                "Invalid book or snapshot")
        require(json.loads(raw)["book"].encode()==book and raw.count(book)==1
                and index.count(book)==index.count(current)==1, "Inconsistent kit identity")
        reviewed = digest(raw.replace(book,previous))
        require(reviewed in SNAPSHOTS and digest(index.replace(book,previous).replace(current,snapshot))
                == SNAPSHOTS[reviewed], "Re-review changed download set or index")
        index_hash = digest(index)
    records = json.loads(raw)["records"]
    require(
        {r["path"] for r in records if r["path"].endswith(".zip")} == set(STEPS),
        "Different kits",
    )
    with (
        tempfile.TemporaryDirectory(dir="/private/tmp") as tmp,
        tempfile.NamedTemporaryFile(dir="/private/tmp") as control,
    ):
        lab = Path(tmp)
        for code in [
            'import socket;socket.socket().bind(("127.0.0.1",0))',
            f'open({control.name!r},"rb")',
        ]:
            denied = run(lab, lab, [python, "-ISB", "-c", code])
            require(
                denied.returncode and b"PermissionError" in denied.stderr,
                "Isolation control failed",
            )
        require(
            b"4.15.4 " in run(lab, lab, ["z3", "--version"]).stdout, "Wrong Z3 version"
        )
    with report.open("x", newline="") as f:
        log = csv.writer(f)
        log.writerow(
            ["path", "sha256", "command", "check", "stdout_sha256", "expected_sha256"]
        )
        for r in records:
            rel = r["path"]
            src = site / rel
            data = src.read_bytes()
            require(digest(data) == r["sha256"], rel)
            with tempfile.TemporaryDirectory(dir="/private/tmp") as tmp:
                lab = Path(tmp)
                target = lab / src.name
                target.write_bytes(data)
                syntax = ["py_compile"] if src.suffix == ".py" else ["zipfile", "-t"]
                args = shlex.split(r["check"])
                require(
                    args == ["python3", "-m", *syntax, src.name], "Unexpected command"
                )
                res = run(lab, lab, [python, *args[1:]])
                require(res.returncode == 0, "Advertised check failed: " + rel)
                if rel in STEPS:
                    read_zip(target, lab)
                log.writerow(
                    [
                        rel,
                        r["sha256"],
                        r["check"],
                        "archive and extraction" if rel in STEPS else "syntax",
                        digest(res.stdout),
                        "",
                    ]
                )
                if rel not in STEPS:
                    continue
                cwd = prepare(rel, lab, site, cache, index_hash)
                for step, expected in STEPS[rel]:
                    cmd = shlex.split(step)
                    exe = node if cmd[0].endswith(".cjs") else python
                    args = [
                        (lab / "offline").as_uri() + "/" if token == "BASE" else token
                        for token in cmd
                    ]
                    reference = (lab / expected).read_bytes() if expected else None
                    res = run(lab, cwd, [exe, *args])
                    require(res.returncode == 0, "Command failed: " + rel + " " + step)
                    if reference is not None:
                        require(
                            res.stdout == reference, "Saved result mismatch: " + rel
                        )
                    if "BASE" in cmd:
                        result = json.loads(res.stdout)["queries"][0]
                        require(
                            result["status"] == "routes" and result["matches"],
                            "No offline matches",
                        )
                    log.writerow(
                        [
                            rel,
                            r["sha256"],
                            step,
                            "stdout matched" if expected else "executed",
                            digest(res.stdout),
                            digest(reference) if expected else "",
                        ]
                    )
                    f.flush()
    print(
        len(records),
        "advertised checks,",
        len(STEPS),
        "ZIPs,",
        sum(map(len, STEPS.values())),
        "functional commands passed",
    )


if __name__ == "__main__":
    replay(*map(Path, sys.argv[1:]))
