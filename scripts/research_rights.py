"""Enumerate path-level scope for original portions of the December research snapshot."""

import csv, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROSE = "CC-BY-4.0"
CODE = "Apache-2.0"
OUT = "excluded-no-grant"
DATA = {
    "memory_fieldwork",
    "geometric_memory",
    "memory_transfer",
    "december_review",
    "decision_studies",
}


def route(s):
    p = Path(s)
    first = p.parts[0]
    if first == "experiments" and len(p.parts) >= 3:
        if any(
            v in s.lower()
            for v in (
                "/imported/",
                "/vendor/",
                "/third_party/",
                "/private/",
                "/raw/",
                "/fixtures/",
                "/archive/",
            )
        ):
            return OUT
        if p.suffix in {".py", ".cjs", ".sh", ".cpp", ".js", ".mjs", ".c", ".h"}:
            return CODE
        if p.name == "README.md":
            return PROSE
        if p.parts[1] in DATA:
            if p.suffix == ".md":
                return PROSE
            if p.suffix in {".csv", ".gz", ".jsonl", ".json", ".sha256", ".tsv"}:
                return CODE
    if first in {"chapters", "training", "inference"} and p.suffix == ".qmd":
        return PROSE
    if s.startswith("editions/reader_manuscript/current/") and p.suffix in {
        ".qmd",
        ".py",
    }:
        return CODE if p.suffix == ".py" else PROSE
    if s in {"README.md", "index.qmd", "appendices/research-experiment-templates.qmd"}:
        return PROSE
    if s.startswith("research/") and p.suffix in {".md", ".qmd", ".svg"}:
        return PROSE
    if s.startswith("research/") and p.suffix in {".csv", ".json", ".py"}:
        return CODE
    if s.startswith(("scripts/", "tests/", "atlas/web/")) and p.suffix in {
        ".py",
        ".cjs",
        ".mjs",
        ".js",
        ".css",
    }:
        return CODE
    return OUT


def paths():
    return sorted(
        subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        .decode()
        .split("\0")[:-1]
    )


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["path", "original_portions_only"])
    for f in paths():
        writer.writerow([f, route(f)])
