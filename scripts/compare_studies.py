"""Compile study-level comparison records into the book's public CSV."""

from pathlib import Path
import csv, hashlib, io, json, subprocess, sys

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "research/results.csv"
BASE = "https://github.com/corbensorenson/asi-stack-book/blob/"
FIELDS = "study date question task_family model sample_size unit baseline baseline_score alternative new_score difference direction winner interval seeds decision limits next_test link licence commit file_sha256".split()


def read(path):
    return (ROOT / path).read_bytes()


def compile_table():
    import research_studies as research

    old = {
        s["id"]: s
        for s in research.studies_from(json.loads(read(research.RECORDS)), read)
    }
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=FIELDS, lineterminator="\n")
    w.writeheader()
    files = [
        ROOT / "research/legacy.json",
        *sorted(ROOT.glob("experiments/*/summary.json")),
    ]
    for path in files:
        rows = json.loads(path.read_text())
        if path.name == "summary.json" and not isinstance(rows, list):
            continue
        for row in rows:
            if row.get("decision") == "draft":
                continue
            r = dict(row)
            if r["study"] in old:
                s = old.pop(r["study"])
                r.update(
                    question=s["question"],
                    date=s["date"],
                    file_sha256=s["result_sha256"],
                    commit=s["source_commit"],
                    path=s["result"],
                    limits=s["limit"],
                    next_test=s["change"],
                )
            else:
                sha = r["commit"]
                blob = subprocess.check_output(
                    ["git", "show", sha + ":" + r["path"]], cwd=ROOT
                )
                r["file_sha256"] = hashlib.sha256(blob).hexdigest()
            r["link"] = BASE + r["commit"] + "/" + r.pop("path")
            r["difference"] = round(r["new_score"] - r["baseline_score"], 6)
            value = r["difference"] * (1 if r["direction"] == "higher" else -1)
            r["winner"] = (
                "alternative" if value > 0 else "baseline" if value < 0 else "tie"
            )
            r["licence"] = (
                "Apache-2.0 for original table entries. See LICENSE.md for source files and exclusions."
            )
            r.setdefault("interval", "not estimated here")
            r.setdefault("seeds", "see source")
            assert set(r) == set(FIELDS) and len(r["commit"]) == 40
            w.writerow(r)
    assert not old, old
    return out.getvalue()


if __name__ == "__main__":
    data = compile_table()
    if "--check" in sys.argv:
        if data != DEST.read_text():
            raise SystemExit("Refresh research/results.csv")
    else:
        DEST.write_text(data)
