"""Shared limits for optional page replays of the frozen Reader artifacts."""

import json
from pathlib import Path

from book_rehearsal import budget
from validation_runtime import execute_guarded, run_directory


def run(work: Path, command: list[str]) -> str:
    """Capture text separately from diagnostics and retain both on failure."""
    root = work.parent.parent
    folder = run_directory(root, "reader-page-check")
    log = folder / "stdout.log"
    stderr = folder / "stderr.log"
    result = execute_guarded(
        command, source_root=root, cwd=work, log=log, stderr_log=stderr,
        timeout=900 if command[0] == "pdftoppm" else 180, max_log_bytes=8 * 1024 * 1024,
        check_resources=lambda: budget(work),
    )
    if result["status"] != "passed" or result["log_truncated"]:
        cause = result["diagnostic_id"] if result["status"] != "passed" else "log_limit"
        raise RuntimeError(f"{command[0]} failed ({cause}). Inspect {folder}")
    text = log.read_text(encoding="utf-8")
    log.unlink()
    stderr.unlink()
    folder.rmdir()
    return text


def verify_report(report: Path, observed: dict) -> None:
    """The versioned report is historical evidence, including on audit failure."""
    if observed["errors"]:
        raise SystemExit("Page inspection failed. " + "\n".join(observed["errors"][:20]))
    if not report.is_file() or json.loads(report.read_bytes()) != observed:
        raise SystemExit(f"Page inspection differs from {report}. Preserve the historical report.")
