"""Bound optional review tools separately from the offline validation of saved records."""

from contextlib import contextmanager
from copy import copy
import hashlib
from io import BytesIO
import json
import os
from pathlib import Path, PurePosixPath
import signal
import stat
import subprocess
from zipfile import BadZipFile, ZipFile

from admission_guard import canonical_access, ordinary
from projection_files import file_identity, install_file_set, replace_bytes
from book_rehearsal import owned_workspace
from validation_runtime import budget, execute_guarded, remove_workspace, run_directory

MAX_LOG = 4 * 1024 * 1024
MAX_RETAINED = 64 * 1024 * 1024


@contextmanager
def review_workspace(root: Path, *, office: bool = False):
    """Keep raster and viewer scratch separate from every previously accepted capture."""
    # An office conversion can call the separate page-raster check.
    work = root / ("build/.office-review" if office else "build/.review-capture")
    ordinary(work)
    work.parent.mkdir(exist_ok=True)
    try:
        work.mkdir(mode=0o700)
    except FileExistsError as error:
        raise ValueError(f"inspect active or interrupted review at {work}") from error

    def interrupt(*_):
        raise KeyboardInterrupt

    with owned_workspace(work):
        previous = signal.signal(signal.SIGTERM, interrupt)
        try:
            budget(work)
            yield work
        finally:
            signal.signal(signal.SIGTERM, previous)


def capture(root: Path, argv: list[str], *, timeout: float = 30, work: Path | None = None,
            env: dict[str, str] | None = None, errors: str = "strict",
            cwd: Path | None = None) -> subprocess.CompletedProcess:
    """Preserve failed diagnostics. Never parse partial stdout as review evidence."""
    build = root / "build"
    ordinary(build)
    retained = 0
    for directory in build.glob("review-tool-*"):
        ordinary(directory)
        if directory.is_dir():
            retained += budget(directory)
            if retained + MAX_LOG + 4096 > MAX_RETAINED:
                raise ValueError("inspect retained build/review-tool-* diagnostics before another capture")
    folder = run_directory(root, "review-tool")
    owned = folder.lstat()
    stdout, stderr = folder / "stdout.log", folder / "stderr.log"

    def monitor():
        budget(folder, *([work] if work is not None else []))

    environment = dict(os.environ if env is None else env)
    if work is not None:
        environment["TMPDIR"] = str(work)
    result = execute_guarded(argv, source_root=root, cwd=cwd or root, log=stdout, stderr_log=stderr,
                             timeout=timeout, max_log_bytes=MAX_LOG, environment=environment,
                             check_resources=monitor)
    reason = result["diagnostic_id"]
    if result["status"] == "passed":
        if result["log_truncated"]:
            reason = "incomplete_output"
        else:
            try:
                completed = subprocess.CompletedProcess(argv, 0, stdout.read_text(encoding="utf-8", errors=errors),
                                                        stderr.read_text(encoding="utf-8", errors="replace"))
            except UnicodeDecodeError:
                reason = "invalid_encoding"
            else:
                remove_workspace(folder, owned)
                return completed
    # Omit the raw command line (possibly a complete browser program) and environment.
    receipt = {k: result[k] for k in ("exit_code", "duration_seconds", "log_truncated", "retained_log_bytes")}
    receipt.update(tool=Path(argv[0]).name, reason=reason, timeout_seconds=timeout)
    (folder / "failure.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    raise RuntimeError(f"{receipt['tool']} {reason}. Inspect {folder}")


def archive_entries(archive: ZipFile) -> list[str]:
    entries = archive.infolist()
    names = archive.namelist()
    if (len(names) > 10000 or len(set(names)) != len(names)
            or sum(item.file_size for item in entries) > 512 * 1024 * 1024
            or sum(item.file_size for item in entries if item.filename.endswith(".xhtml")) > 32 * 1024 * 1024
            or any(item.file_size > 64 * 1024 * 1024 for item in entries)):
        raise ValueError("duplicate or oversized Reader package entries")
    return names


@contextmanager
def repair_archive(root: Path, path: Path, default: Path, *, check: bool):
    """Permit only validated edits to existing entries in a disposable package."""
    limit = 64 * 1024 * 1024
    if (".." in path.parts or not path.is_relative_to(root / "build") or path.suffix != default.suffix):
        raise ValueError(f"expected a {default.suffix} review package below build/")
    with canonical_access(root, write=not check):
        prior = file_identity(path, limit)
        if not prior or path.stat().st_nlink != 1:
            raise ValueError(f"missing or multiply linked review package: {path}")
        if list(path.parent.glob(f".{path.name}.*.incomplete")):
            raise ValueError(f"inspect interrupted package replacement beside {path}")
        expected = None
        if path == default:
            record = root / "editions/reader_manuscript/v1_0/curated_format_probe_manifest.json"
            record_id = file_identity(record, limit)
            manifest = json.loads(record.read_bytes())
            fmt = default.suffix[1:]
            expected = manifest[fmt + "_content_audit"]["source_sha256"]
            if prior[-1] not in (manifest["inspection_summary"][fmt]["sha256"], expected):
                raise ValueError("preserve the differing package. Inspect it in a separate review directory")

        def unchanged():
            if (file_identity(path, limit) != prior or path.stat().st_nlink != 1
                    or (expected is not None and file_identity(record, limit) != record_id)):
                raise ValueError("review package or inspection record changed during repair")

        try:
            with ZipFile(path) as source:
                names = archive_entries(source)
                if sum(item.file_size for item in source.infolist()) > 2 * limit:
                    raise ValueError("expanded review package exceeds 128 MiB")
                for info in source.infolist():
                    name = PurePosixPath(info.filename)
                    if (not name.parts or name.is_absolute() or ".." in name.parts or "\\" in info.filename
                            or name.as_posix() != info.filename.rstrip("/") or info.flag_bits & 1
                            or stat.S_ISLNK(info.external_attr >> 16)):
                        raise ValueError(f"unexpected package member: {info.filename}")
                edits = {}
                yield source, edits
                if not set(edits).issubset(names):
                    raise ValueError("repair attempted to add an unexpected package member")
                result = None
                digest = prior[-1]
                if edits:
                    output = BytesIO()
                    with ZipFile(output, "w") as target:
                        target.comment = source.comment
                        for info in source.infolist():
                            data = edits[info.filename] if info.filename in edits else source.read(info)
                            target.writestr(copy(info), data)
                            if output.tell() > limit:
                                raise ValueError("repaired package exceeds 64 MiB")
                    if output.tell() > limit:
                        raise ValueError("repaired package exceeds 64 MiB")
                    result = output.getvalue()
                    digest = hashlib.sha256(result).hexdigest()
                    with ZipFile(output) as candidate:
                        if archive_entries(candidate) != names or candidate.testzip() is not None:
                            raise ValueError("repaired package failed inventory or checksum validation")
                        if any(candidate.read(key) != body for key, body in edits.items()):
                            raise ValueError("repaired package does not contain the requested text")
                elif source.testzip() is not None:
                    raise ValueError("package checksum failed")
        except BadZipFile as error:
            raise ValueError("invalid Reader package") from error
        unchanged()
        if expected is not None and digest != expected:
            raise ValueError("repair differs from the reviewed package. Preserve the original")
        if result is not None and not check:
            budget(path.parent, incoming=len(result))

            def validate_stage(temp):
                if file_identity(temp, limit)[-1] != digest:
                    raise ValueError("staged package failed byte verification")
                unchanged()

            print(f"Replacing validated review package {path.relative_to(root)}")
            replace_bytes(path, result, check_stage=validate_stage)


def review_spine(root: Path, edition: Path) -> tuple[Path, Path]:
    snapshot = edition / "manifest.json"
    structure = root / "book_structure.json"
    for path in (snapshot, structure):
        file_identity(path, 16 * 1024 * 1024)
    ids = json.loads(snapshot.read_bytes())["historical_spine_snapshot"]["chapter_ids"]
    parts = json.loads(structure.read_bytes())["parts"]
    if not ids or ids != [c["id"] for part in parts for c in part["chapters"]]:
        raise ValueError("preserve the historical Reader review, the chapter selection has changed")
    return snapshot, structure


def review_pair(root: Path, result: Path, doc: Path, *, observe, validate_result, render_doc,
                validate_doc, sources, write_manifest: bool, write_doc: bool,
                edition: Path | None = None) -> dict:
    """Check a v1.0 review or install missing exact records without replacing history."""
    stage = root / "build/.reader-review-incomplete"
    limit = 16 * 1024 * 1024
    with canonical_access(root, write=write_manifest or write_doc):
        ordinary(stage)
        if stage.exists():
            raise ValueError(f"inspect interrupted Reader review at {stage}")
        prior = {p: file_identity(p, limit) for p in (result, doc)}
        if write_manifest:
            snapshot, structure = review_spine(root, edition or result.parent)

            def inputs():
                paths = [snapshot, structure, *sources()]
                if any(".." in p.parts or not p.is_relative_to(root) for p in paths):
                    raise ValueError("unexpected Reader input path")
                return {p: file_identity(p, 128 * 1024 * 1024) for p in paths}

            before = inputs()
            if None in before.values():
                raise ValueError("missing Reader review input")
            value = observe()
        else:
            if prior[result] is None:
                raise ValueError(f"missing Reader review: {result}")
            value = json.loads(result.read_bytes())
        if not isinstance(value, dict):
            raise ValueError("expected a Reader review object")
        errors = validate_result(value)
        if errors:
            raise ValueError("\n".join(errors))
        text = render_doc(value)
        validate_doc(text, errors)
        if errors:
            raise ValueError("\n".join(errors))
        outputs = {doc: text.encode(), result: (json.dumps(value, indent=2) + "\n").encode()}

        def verify():
            if write_manifest and inputs() != before:
                raise ValueError("Reader review inputs changed during capture")
            return outputs

        verify()
        for path, data in outputs.items():
            if file_identity(path, limit) != prior[path]:
                raise ValueError(f"Reader review changed during validation: {path}")
            if prior[path] is None:
                if not (write_doc if path == doc else write_manifest):
                    raise ValueError(f"missing companion review file: {path}")
            elif path.read_bytes() != data:
                raise ValueError(f"preserve differing Reader review for separate reconciliation: {path}")
        if write_doc or write_manifest:
            install_file_set(root, stage, result, outputs, verify, create_only=frozenset(outputs))
        return value


def format_review(root: Path, manifest_path: Path, source: Path, section: str, *,
                  write: bool, observe, validate=None, report: Path | None = None,
                  command: str = "", report_type: str = "", needs_chapters: bool = False) -> dict:
    """Bind a format observation to its input and the other sections before installation."""
    from validate_curated_reader_format_probe_manifest import validate_manifest

    stage = root / "build/.reader-review-incomplete"
    limit = 16 * 1024 * 1024
    with canonical_access(root, write=write):
        ordinary(stage)
        if stage.exists():
            raise ValueError(f"inspect interrupted Reader review at {stage}")
        paths = [source]
        if write or needs_chapters:
            paths.extend(review_spine(root, manifest_path.parent))

        def inputs():
            return {p: file_identity(p, 128 * 1024 * 1024) for p in paths}

        before = inputs()
        if None in before.values():
            raise ValueError(f"missing historical review input for {section}")
        prior = {manifest_path: file_identity(manifest_path, limit)}
        if report is not None:
            prior[report] = file_identity(report, limit)
        manifest = json.loads(manifest_path.read_bytes())
        recorded = manifest.get(section)
        if recorded is not None and recorded.get("source_sha256") != before[source][-1]:
            raise ValueError(f"preserve {section}, the artifact differs from the reviewed version")
        observed = observe()
        if validate:
            errors = validate(observed)
            if errors:
                raise ValueError("\n".join(errors))
        if (observed["source_sha256"] != before[source][-1]
                or observed["source_artifact"] != source.relative_to(root).as_posix()
                or inputs() != before):
            raise ValueError(f"input changed during {section}")
        if (not write or section in manifest) and recorded != observed:
            raise ValueError(f"preserve {section} for separate reconciliation")
        manifest[section] = observed
        outputs = {}
        if write and report is not None:
            for key, value in (("source_commands", command), ("local_report_refs", report.relative_to(root).as_posix())):
                if value not in manifest.setdefault(key, []):
                    manifest[key].append(value)
            data = {"schema_version": "0.1", "review_type": report_type, "manifest": observed}
            outputs[report] = (json.dumps(data, indent=2) + "\n").encode()

        def verify():
            if inputs() != before:
                raise ValueError(f"inputs changed before accepting {section}")
            errors = validate_manifest(manifest)
            if errors:
                raise ValueError("\n".join(errors))
            return outputs

        outputs[manifest_path] = (json.dumps(manifest, indent=2) + "\n").encode()
        verify()
        if any(file_identity(p, limit) != prior[p] for p in prior):
            raise ValueError(f"review files changed during {section}")
        if write:
            if report is not None:
                report.parent.mkdir(parents=True, exist_ok=True)
            install_file_set(root, stage, manifest_path, outputs, verify, expected=prior, export=report,
                             create_only=frozenset({report}) if report else frozenset())
        return observed
