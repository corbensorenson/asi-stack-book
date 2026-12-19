"""Coordinate small updates to authored text and the reports derived from it."""

from __future__ import annotations

from pathlib import Path
import re

from admission_guard import canonical_access, ordinary
from projection_files import ProjectionFiles, file_identity, install_file_set


def check_stages(root: Path, *names: str) -> Path:
    # These commands can each change the same compact status table. A hard
    # stop releases flock but leaves evidence that the table may be partial.
    stages = [root / "build" / f".{name}-incomplete" for name in names]
    for stage in stages:
        ordinary(stage)
        if stage.exists():
            raise ValueError(f"inspect the interrupted refresh at {stage}")
    return stages[0]


STATUS_GROUPS = ("status", "human-view-ledger", "scaffold")
SCAFFOLD_GROUPS = ("scaffold", "status", "human-view-ledger")


class TextPreview(ProjectionFiles):
    """Plan in memory. Capture each destination before reading or patching it."""

    def __init__(self):
        super().__init__(write=False)
        self.before = {}
        self.endings = {}

    def remember(self, path):
        if path not in self.before:
            self.before[path] = file_identity(path, 16 * 1024 * 1024)

    def text(self, path):
        self.remember(path)
        if path in self.outputs:
            return self.outputs[path].replace("\r\n", "\n")
        text = path.read_bytes().decode("utf-8")
        if "\r" in text:
            other = text.replace("\r\n", "")
            self.endings[path] = None if "\r" in other or "\n" in other else "\r\n"
        return text.replace("\r\n", "\n")

    def exists(self, path):
        exists = super().exists(path)
        if not exists:
            self.before.setdefault(path, None)
        return exists

    def write(self, path, text, **kwargs):
        self.remember(path)
        ending = self.endings.get(path, "\n")
        if not ending:
            raise ValueError(f"inspect mixed line endings before refreshing {path}")
        if ending == "\r\n":
            text = text.replace("\r\n", "\n").replace("\n", ending)
        super().write(path, text, **kwargs)

    def install(self, root, stage, prepare, *, last=None):
        if not self.outputs:
            return 0

        def rebuild():
            fresh = prepare()
            # A generated stub or reconciliation may disappear from the plan
            # after installation. Its installed bytes must still match exactly.
            for path in self.outputs.keys() - fresh.outputs.keys():
                if file_identity(path, 16 * 1024 * 1024) is None or path.read_bytes() != self.outputs[path].encode():
                    raise ValueError(f"proposal disappeared during refresh: {path}")
                fresh.outputs[path] = self.outputs[path]
            return fresh.outputs

        return install_file_set(root, stage, last or next(reversed(self.outputs)), self.outputs, rebuild,
                                expected=self.before)


def refresh(root, groups, prepare, *, write, destinations=()):
    """Run one validation under a shared lease or install its checked outputs together."""
    def plan():
        files = TextPreview()
        for path in destinations:
            files.remember(path)
        return files, prepare(files)

    with canonical_access(root, write=write):
        stage = check_stages(root, *groups)
        files, result = plan()
        if write:
            files.install(root, stage, lambda: plan()[0])
        return result


def status_row(text: str, row: str) -> str:
    """Change one owned line, retaining unrelated lines and the final newline."""
    label = row.split("|")[1].strip()
    pattern = re.compile(rf"^\|[ \t]*{re.escape(label)}[ \t]*\|[^\n]*$", re.MULTILINE)
    result, count = pattern.subn(lambda _: row, text)
    if count != 1:
        raise ValueError(f"expected exactly one {label} row, found {count}")
    return result


class LedgerInputError(ValueError):
    """Validation found a defect in a ledger input."""


def refresh_ledger(root, args, ledger, status, collect, report, compact, check):
    """Share the installation protocol while preserving each ledger's acceptance checks."""
    def prepare(files):
        metrics, errors = collect()
        if errors or not metrics:
            raise LedgerInputError(*(errors or ["missing ledger metrics"]))
        body, row = report(metrics, errors), compact(metrics)
        if args.write:
            files.write(ledger, body)
        if args.write_status_row:
            files.write(status, status_row(files.text(status), row))
        if not args.write and not args.write_status_row:
            check(body, row, errors)
        return metrics, errors

    try:
        return refresh(root, STATUS_GROUPS, prepare, write=args.write or args.write_status_row,
                       destinations=(ledger, status))
    except LedgerInputError as error:
        return {}, list(error.args)
