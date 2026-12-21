"""Assemble the reviewed v4 handback from local evidence. Never deploy it."""
import csv
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
from unpack import EXPECTED

here = Path(__file__).parent / "tests"
audit, out = map(Path, sys.argv[1:])
checks = out / "checks"
rc = checks / "rc"


def read(path):
    return json.loads(path.read_bytes())


def rows(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f, delimiter="|" if path.suffix == ".psv" else ","))


def write(name, data):
    with (out / name).open("w", newline="") as f:
        writer = csv.DictWriter(f, list(data[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


def sha(path):
    return hashlib.file_digest(path.open("rb"), "sha256").hexdigest()


manifest = out / "manifest.json"
assert sha(manifest) == EXPECTED == read(rc / "inventory.json")["manifest"]
release = read(manifest)["release"]
revision = release["source_commit"]
versions = read(checks / "versions.json")
base = versions["site"]["url"]
native = versions["site"]["versions"][0][1]["commit_sha"]
assert native.startswith("dbd3310b") and versions["site"]["users"] == ["owner"]
for name, count in (("hosted", 102), ("restored", 16), ("reverted", 16)):
    test = read(checks / (name + ".json"))
    assert len(test["samples"]) == count and all(r["ok"] for r in test["samples"])
    assert test["edition"] == (read(out / "objects1/edition.json")["id"] if name == "reverted" else EXPECTED)
qa = rows(audit / "acceptance.csv")
assert qa == rows(here / "acceptance.csv") and len(qa) == 42
for q, result in zip(qa, rows(here / "results.psv"), strict=True):
    assert q["id"] == result["id"]
    q.update(result, revision=revision, manifest=EXPECTED, owner="Owner" if result["status"] == "Pending" else "Atlas engineering")
    evidence = [(checks / p).resolve() for p in result["evidence"].split()]
    assert all(p.stat().st_size > 0 for p in evidence)
    q["evidence"] = " ".join(str(p.relative_to(out.resolve())) for p in evidence)
write("acceptance.csv", qa)
tasks = rows(here / "tasks.psv")
assert len(tasks) == 16
for item, record in zip(tasks, read(audit / "work-items.json")["items"], strict=True):
    assert item["id"] == record["id"]
    cases = [q for q in qa if q["ticket"] == item["id"]]
    item.update(title=record["title"], checks=" ".join(q["id"] for q in cases), sample=base+item["destination"],
                revision=revision, receipt=" ".join(sorted({p for q in cases for p in q["evidence"].split()})))
write("tasks.csv", tasks)
records = rows(rc / "paths.csv")
records.append(dict(path="explore/manifest.json", object="release manifest", destination="/explore/manifest.json",
                    status="native", revision=revision, sha256=EXPECTED, bytes=manifest.stat().st_size, media="application/json",
                    ticket="M01", fallback="explore/release.json", verification="external SHA-256", limitation="Self hash held outside manifest"))
baseline = {r["path"]:r["local_build_sha256"] for r in rows(audit / "files.csv")}
assert set(baseline) <= {r["path"] for r in records} and len(records) == 14890
for r in records:
    r.update(access="owner-only", receipt="checks/worker.log", sample=base + r["destination"])
    if r["path"] in baseline:
        assert baseline[r["path"]] == r["original_audit"]
write("paths.csv", records)
print("Audit to approved changes", sum(r["path"] in baseline and r["approved"] != baseline[r["path"]] for r in records))
receipt = dict(release, site=base, version=4, native=native, history=versions["history"], frontend_commit="28532e8348bbb309853c899b10ed53e7096025a9",
               deployment_package=sha(out/"private.tar"), actions_zip=sha(out/"ci.zip"), manifest_sha256=EXPECTED,
               results=dict(Counter(q["status"] for q in qa)), routes=len(records), objects=read(out/"release/edition.json")["blocks"])
(out/"receipt.json").write_text(json.dumps(receipt, indent=2)+"\n")
print(receipt["results"])
