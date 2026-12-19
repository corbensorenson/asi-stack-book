"""Preview and install validated projections. Callers own domain acceptance."""

from __future__ import annotations

from collections.abc import Callable, Mapping
import hashlib
import json
import os
import stat
from pathlib import Path
import sys
import tempfile


class ProjectionFiles:
    def __init__(self, *, write: bool = True):
        self.write_enabled = write
        self.outputs: dict[Path, str] = {}

    def text(self, path: Path) -> str:
        return self.outputs[path] if path in self.outputs else path.read_text(encoding="utf-8")

    def exists(self, path: Path) -> bool:
        return path in self.outputs or path.exists()

    def write(self, path: Path, text: str, *, check_stage: Callable[[Path], None] | None = None) -> None:
        check_destination(path)
        self.outputs[path] = text
        if not self.write_enabled or (check_stage is None and path.is_file() and path.read_text(encoding="utf-8") == text):
            return
        replace_bytes(path, text.encode("utf-8"), check_stage=check_stage)

    def changes(self, root: Path) -> list[dict]:
        rows = []
        for path, text in self.outputs.items():
            desired = text.encode("utf-8")
            prior = path.read_bytes() if path.is_file() else None
            if prior == desired:
                continue
            rows.append({"path": path.relative_to(root).as_posix(),
                         "operation": "add" if prior is None else "update",
                         "before_sha256": hashlib.sha256(prior).hexdigest() if prior is not None else None,
                         "after_sha256": hashlib.sha256(desired).hexdigest(),
                         "before_bytes": len(prior) if prior is not None else None,
                         "after_bytes": len(desired)})
        return rows


def check_destination(path: Path) -> None:
    if path.is_symlink() or any(parent.is_symlink() for parent in path.parents):
        raise ValueError(f"projection output must not traverse a symlink: {path}")
    if path.exists() and not path.is_file():
        raise ValueError(f"projection output is not a regular file: {path}")


def replace_bytes(path: Path, data: bytes, *, check_stage: Callable[[Path], None] | None = None) -> None:
    """Stage beside the destination so the final replacement stays on one filesystem."""
    check_destination(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Each individual projection appears complete. This does not claim a
    # multi-file transaction; dependent checks still gate the whole set.
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="wb", dir=path.parent,
                                         prefix=f".{path.name}.", suffix=".incomplete", delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        if path.exists():
            os.chmod(temporary, path.stat().st_mode & 0o777)
        else:
            os.chmod(temporary, 0o644)
        if check_stage is not None:
            check_stage(temporary)
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def manifest_bytes(path: Path) -> bytes | None:
    """Read the proposed replacement target, refusing aliases and special files."""
    if path.is_symlink() or any(parent.is_symlink() for parent in path.parents):
        raise ValueError(f"manifest must not traverse a symlink: {path}")
    if not path.exists():
        return None
    if not path.is_file():
        raise ValueError(f"manifest must be a regular file: {path}")
    return path.read_bytes()


def install_manifest(path: Path, previous: bytes | None, value: dict, rebuild: Callable[[], dict],
                     *, clock_field: str | None = None, ensure_ascii: bool = True) -> None:
    """Install a single deterministic JSON output after a fresh comparison."""
    text = json.dumps(value, indent=2, allow_nan=False, ensure_ascii=ensure_ascii) + "\n"
    expected = text.encode("utf-8")
    if manifest_bytes(path) != previous:
        raise ValueError(f"manifest changed during generation: {path}")
    if previous == expected:
        return

    def check_stage(staged: Path) -> None:
        current = rebuild()
        if clock_field is not None:
            # Ignore elapsed wall time only. Source revisions must still agree.
            current = {**current, clock_field: value[clock_field]}
        if current != value:
            raise ValueError(f"manifest inputs changed during generation: {path}")
        if staged.is_symlink() or staged.read_bytes() != expected:
            raise ValueError(f"staged manifest changed before installation: {staged}")
        if manifest_bytes(path) != previous:
            raise ValueError(f"manifest changed before installation: {path}")

    operation = "Replacing" if previous is not None else "Creating"
    print(f"{operation} {path}", file=sys.stderr, flush=True)
    ProjectionFiles().write(path, text, check_stage=check_stage)


def file_identity(path: Path, limit: int) -> tuple | None:
    """Detect both in-place edits and replacement with a different inode."""
    check_destination(path)
    if not path.exists():
        return None
    info = path.stat()
    if info.st_size > limit:
        raise ValueError(f"oversized projection: {path}")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    return info.st_dev, info.st_ino, stat.S_IMODE(info.st_mode), digest


def install_text_set(root: Path, stage: Path, manifest: Path, outputs: dict[Path, str],
                     rebuild: Callable[[], dict[Path, str]]) -> int:
    return install_file_set(root, stage, manifest, outputs, rebuild)


def install_file_set(root: Path, stage: Path, manifest: Path, outputs: Mapping[Path, str | bytes],
                     rebuild: Callable[[], Mapping[Path, str | bytes]], *,
                     create_only: frozenset[Path] = frozenset(), limit: int = 16 * 1024 * 1024,
                     export: Path | None = None, expected: Mapping[Path, tuple | None] | None = None) -> int:
    """Install changed files under a caller-held exclusive source lease.

    Exact downloads may be added, but never replaced. The aggregate limit
    covers the entire proposed set even when only a single file changes.

    A swap keeps the original inode until the whole set is checked. A killed
    process or concurrent edit can leave an incomplete stage for inspection.
    Uncoordinated readers can see intermediate states, so publish the manifest
    last and require consumers to validate its bindings.
    """
    import signal
    from admission_guard import ordinary
    from validation_runtime import budget, remove_workspace
    from build_tested_site_bundle import exchange_directories, install_directory_noreplace, sync_directory, sync_stage

    ordinary(stage)
    if stage.parent != root / "build" or not stage.name.startswith(".") or stage.name in (".", ".."):
        raise ValueError("expected a private staging directory directly under build")
    if stage.exists():
        raise ValueError(f"inspect the active or interrupted projection at {stage}")
    if manifest not in outputs or not outputs:
        raise ValueError("missing projection manifest")
    if not create_only.issubset(outputs):
        raise ValueError("missing create-only projection")
    # A separately named binary export can accompany a source refresh. Its
    # destination must support the same atomic renames as the staging area.
    if export is not None:
        if (not export.is_absolute() or not isinstance(outputs.get(export), bytes)
                or export == manifest or export.is_relative_to(stage) or not export.parent.is_dir()
                or export.parent.stat().st_dev != root.stat().st_dev):
            raise ValueError("combined export needs a separate file on the project filesystem")
    desired = {}
    size = 0
    for path, value in outputs.items():
        data = value if isinstance(value, bytes) else value.encode("utf-8")
        size += len(data)
        if size > limit:
            raise ValueError(f"projection exceeds {limit} bytes")
        desired[path] = data

    def inspect(path):
        return file_identity(path, limit)

    before = {}
    for path in outputs:
        if (".." in path.parts or ".git" in path.parts
                or (path != export and (not path.is_relative_to(root) or path.is_relative_to(root / "build")))):
            raise ValueError(f"invalid projection output: {path}")
        before[path] = inspect(path)
        if expected is not None and path not in create_only and before[path] != expected.get(path):
            raise ValueError(f"projection output changed during generation: {path}")
    changed = [path for path, data in desired.items()
               if not before[path] or before[path][-1] != hashlib.sha256(data).hexdigest()]
    for path in changed:
        if path in create_only and before[path] is not None:
            raise ValueError(f"refusing to replace existing download: {path}")
    if not changed:
        return 0
    changed.sort(key=lambda path: path == manifest)
    stage.parent.mkdir(exist_ok=True)
    stage.mkdir(mode=0o700)
    owned = stage.lstat()
    prepared = {}
    attempted = []
    created = {}
    safe_to_remove = True

    def interrupt(*_):
        raise KeyboardInterrupt

    previous = signal.signal(signal.SIGTERM, interrupt)
    try:
        budget(stage, incoming=sum(len(desired[path]) for path in changed))
        pending = {path: stage / str(number) for number, path in enumerate(changed)}
        for path, candidate in pending.items():
            with candidate.open("xb") as stream:
                stream.write(desired[path])
            candidate.chmod(before[path][2] if before[path] else 0o644)
            prepared[path] = inspect(candidate)
            if prepared[path][-1] != hashlib.sha256(desired[path]).hexdigest():
                raise ValueError(f"staging mismatch: {path}")
        journal = {"state": "incomplete", "manifest": str(manifest.relative_to(root)), "files": [
            {"path": str(path.relative_to(root) if path.is_relative_to(root) else path), "slot": candidate.name,
             "before": before[path], "after": prepared[path]} for path, candidate in pending.items()]}
        (stage / "staging.json").write_text(json.dumps(journal, indent=2) + "\n", encoding="utf-8")
        sync_stage(stage)
        if rebuild() != outputs or any(inspect(path) != prior for path, prior in before.items()):
            raise ValueError("projection sources or prior outputs changed during staging")
        for path, candidate in pending.items():
            if inspect(path) != before[path] or inspect(candidate) != prepared[path]:
                raise ValueError(f"changed before projection install: {path}")
            for directory in reversed(path.parents):
                if directory != root and directory.is_relative_to(root) and not directory.exists():
                    directory.mkdir()
                    created[directory] = directory.lstat()
            print(f"Installing {path}", file=sys.stderr, flush=True)
            attempted.append(path)
            if before[path]:
                exchange_directories(candidate, path)
            else:
                install_directory_noreplace(candidate, path)
            if inspect(candidate) != before[path] or inspect(path) != prepared[path]:
                raise ValueError(f"changed during projection install: {path}")
            sync_directory(path.parent)
        if rebuild() != outputs or any(inspect(path) != prepared.get(path, before[path]) for path in outputs):
            raise ValueError("projection changed before acceptance")
        sync_directory(stage)
        return len(changed)
    except BaseException:
        if attempted:
            safe_to_remove = False
            conflicts = []
            for path in reversed(attempted):
                candidate = pending[path]
                try:
                    pair = inspect(path), inspect(candidate)
                    if pair == (before[path], prepared[path]):
                        continue
                    if pair != (prepared[path], before[path]):
                        raise ValueError("concurrent change during rollback")
                    if before[path]:
                        exchange_directories(candidate, path)
                    else:
                        install_directory_noreplace(path, candidate)
                    if inspect(path) != before[path] or inspect(candidate) != prepared[path]:
                        raise ValueError("rollback could not be verified")
                    sync_directory(path.parent)
                except (OSError, ValueError) as error:
                    # Preserve this pair, but still restore other independent files.
                    conflicts.append(f"{path} ({error})")
            if conflicts:
                raise ValueError(f"Inspect {stage} for rollback conflicts in {', '.join(conflicts)}")
            safe_to_remove = True
        for directory, prior in reversed(created.items()):
            # Leave any new material or replaced directory for its owner.
            try:
                ordinary(directory)
                if os.path.samestat(directory.lstat(), prior):
                    directory.rmdir()
            except (OSError, ValueError):
                pass
        raise
    finally:
        signal.signal(signal.SIGTERM, previous)
        if safe_to_remove:
            remove_workspace(stage, owned)
