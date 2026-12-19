#!/usr/bin/env python3
"""Render selected reader-edition formats and record actual outcomes.

This helper generates the reader-edition Quarto source, runs Quarto for the
requested formats, snapshots each successful format output under the ignored
reader workspace, and writes a local render report. It does not publish
artifacts and it does not mark a release complete. A major-version edition still
needs review and an edition release record.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import tempfile

import build_reader_edition
from book_rehearsal import budget
from build_tested_site_bundle import file_rows
from validation_runtime import execute_guarded, run_directory

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = ROOT / "build" / "reader_edition"
DEFAULT_FORMATS = ("html", "epub", "docx")
FORMAT_EXTENSIONS = {
    "html": [".html"],
    "epub": [".epub"],
    "docx": [".docx"],
    "pdf": [".pdf"],
}
PRESERVED_ARTIFACT_DIR = "format_artifacts"


def run_render(source: Path, fmt: str) -> dict[str, object]:
    """Run each format against clean sources, retaining only verified snapshots."""
    if fmt not in FORMAT_EXTENSIONS:
        raise ValueError(f"unsupported Reader format: {fmt}")
    work = source.parent
    snapshot = source / PRESERVED_ARTIFACT_DIR / fmt
    if snapshot.exists() or snapshot.is_symlink():
        raise ValueError(f"preserving existing snapshot at {snapshot}")
    command = ["quarto", "render", "--to", fmt]
    with tempfile.TemporaryDirectory(dir=work, prefix="render-") as temp_dir:
        directory = Path(temp_dir) / "source"
        shutil.copytree(source, directory, ignore=shutil.ignore_patterns(PRESERVED_ARTIFACT_DIR))
        folder = run_directory(ROOT, "reader-render")
        log = folder / f"{fmt}.log"
        result = execute_guarded(
            command, source_root=ROOT, cwd=directory, log=log,
            timeout=1800 if fmt == "pdf" else 900, max_log_bytes=4 * 1024 * 1024,
            check_resources=lambda: budget(work),
        )
        site = directory / "_reader_site"
        artifacts = []
        site_files = []
        if result["status"] == "passed" and not result["log_truncated"] and site.is_dir():
            if site.is_symlink():
                raise ValueError(f"linked Reader site. Inspect {log}")
            for path in site.rglob("*"):
                if path.is_symlink() or not (path.is_file() or path.is_dir()):
                    raise ValueError(f"unsafe Reader snapshot entry. Inspect {log}")
                if path.is_file():
                    site_files.append(path)
                    if path.suffix in FORMAT_EXTENSIONS[fmt] and path.stat().st_size:
                        artifacts.append(path)
        status = result["status"]
        if status == "passed" and not artifacts:
            status = "log_limit" if result["log_truncated"] else "missing_artifact"
        record = {
            "format": fmt, "status": "rendered" if status == "passed" else "failed",
            "returncode": result["exit_code"], "command": " ".join(command),
            "artifacts": [], "preserved_artifacts": [],
            "log_excerpt": log.read_bytes()[-4000:].decode("utf-8", errors="replace"),
        }
        if status != "passed":
            record.update(reason=status, log=str(log))
            return record
        snapshot.mkdir(parents=True)
        # Move within the private workspace. Quarto caches and scratch files
        # disappear with this format's source copy.
        for path in site_files if fmt == "html" else artifacts:
            target = snapshot / path.relative_to(directory)
            target.parent.mkdir(parents=True, exist_ok=True)
            path.rename(target)
        record["artifacts"] = sorted(str((snapshot / path.relative_to(directory)).relative_to(source))
                                     for path in artifacts)
        record["preserved_artifacts"] = sorted(str(path.relative_to(source))
                                               for path in snapshot.rglob("*") if path.is_file())
        log.unlink()
        folder.rmdir()
        return record


def write_report(
    output_dir: Path,
    profile_id: str,
    generation_summary: dict[str, object],
    render_records: list[dict[str, object]],
) -> dict[str, object]:
    report = {
        "schema_version": "0.1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_profile": profile_id,
        "reader_generation": generation_summary,
        "format_results": render_records,
        "review_status": "review_required",
        "non_claims": [
            "This report records local render attempts only.",
            "A rendered file is not a published major-version edition until reviewed and listed in an edition release record.",
            "Preserved artifacts are local snapshots in an ignored review workspace, not release artifacts.",
            "PDF may fail on machines without local Quarto PDF dependencies.",
            "Audio artifacts are not produced by this reader-format renderer."
        ],
    }
    (output_dir / "reader_render_report.json").write_text(
        json.dumps(report, indent=2) + "\n",
        encoding="utf-8",
    )
    return report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default="reader_release", help="reader profile id to generate")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="generated reader-edition source directory")
    parser.add_argument(
        "--formats",
        nargs="+", choices=sorted(FORMAT_EXTENSIONS),
        default=list(DEFAULT_FORMATS),
        help="Quarto formats to render, for example: html epub docx pdf",
    )
    parser.add_argument("--include-pdf", action="store_true", help="also attempt PDF if it is not already listed")
    parser.add_argument("--stop-on-fail", action="store_true", help="stop after the first failed format render")
    parser.add_argument("--check", action="store_true", help="validate setup in a temporary reader workspace without rendering formats")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    formats = list(dict.fromkeys(args.formats + (["pdf"] if args.include_pdf else [])))

    if shutil.which("quarto") is None:
        raise SystemExit("Reader formats require quarto on PATH.")
    output = Path(args.output)
    if not args.check:
        build_reader_edition.check_destination(output)
    with build_reader_edition.checked_workspace(
        args.profile, extra=("scripts/render_reader_formats.py",)
    ) as (directory, summary, inputs, guard):
        if args.check:
            print(f"Reader format render check passed: {summary['chapters']} chapters ready for formats {', '.join(formats)}.")
            return
        sources = file_rows(directory)
        records = []
        for fmt in formats:
            record = run_render(directory, fmt)
            records.append(record)
            print(f"{fmt}: {record['status']}")
            if record["status"] != "rendered":
                print(f"{record['reason']}. Inspect {record['log']}")
                if args.stop_on_fail or record["reason"] == "cancelled":
                    break
        if any(record["status"] != "rendered" for record in records):
            raise SystemExit("Reader rendering failed. Existing output preserved.")
        current = file_rows(directory)
        if [row for row in current if not row["path"].startswith(PRESERVED_ARTIFACT_DIR + "/")] != sources:
            raise ValueError("Reader sources changed while rendering")
        actual = {row["path"] for row in current if row["path"].startswith(PRESERVED_ARTIFACT_DIR + "/")}
        if actual != {name for record in records for name in record["preserved_artifacts"]}:
            raise ValueError("snapshot inventory changed while rendering")
        write_report(directory, args.profile, {**summary, "output_dir": str(output)}, records)
        build_reader_edition.install_workspace(output, directory, summary, inputs, guard, rendered=True)
    print(f"Reader render report wrote: {output / 'reader_render_report.json'}")


if __name__ == "__main__":
    main()
