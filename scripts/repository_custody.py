"""Read exact historical inputs without confusing them with the worktree."""

from __future__ import annotations

import hashlib
import io
import os
from pathlib import Path, PurePosixPath
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
RELEASE_TAG = r"(?:v[0-9]+(?:\.[0-9]+){2}|reader-[0-9]{4}-[0-9]{2}-[0-9]{2})"
GIT_REQUIREMENT = re.compile(r"git:(?:(" + RELEASE_TAG + r")@)?([0-9a-f]{40})")


def offline_git_environment() -> dict[str, str]:
    return {**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": "",
            "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0", "GIT_NO_REPLACE_OBJECTS": "1"}


def verify_revision(expected: str, *, tag: str | None = None, root: Path = ROOT) -> str:
    """Fail before a historical check if a commit is missing or its tag moved."""
    if not re.fullmatch("[0-9a-f]{40}", expected):
        raise ValueError("expected a full lowercase Git commit")
    if tag is not None and not re.fullmatch(RELEASE_TAG, tag):
        raise ValueError("expected a version tag")
    ref = f"refs/tags/{tag}" if tag else expected
    result = subprocess.run(
        ["git", "rev-parse", "-q", "--verify", f"{ref}^{{commit}}"],
        cwd=root, capture_output=True, timeout=30, env=offline_git_environment(),
    )
    if result.returncode or result.stdout.strip() != expected.encode():
        raise ValueError(f"required local revision {ref} must resolve to {expected}")
    return expected


def _blob_id(data: bytes) -> str:
    identity = hashlib.sha1(f"blob {len(data)}\0".encode(), usedforsecurity=False)
    identity.update(data)
    return identity.hexdigest()


def historical_files(commit: str, paths: list[str], *, root: Path = ROOT,
                     max_bytes: int = 64 * 1024 * 1024) -> dict[str, bytes]:
    """Resolve one immutable selection, then read each distinct blob once."""
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("historical custody requires a full lowercase commit SHA")
    names = list(dict.fromkeys(paths))
    if not names or len(names) > 512 or max_bytes <= 0:
        raise ValueError("expected 1 to 512 paths and a positive byte limit")
    for name in names:
        path = PurePosixPath(name)
        if (path.is_absolute() or not path.parts or ".." in path.parts or path.as_posix() != name
                or not name.isprintable() or len(name.encode()) > 4096):
            raise ValueError(f"invalid historical custody path: {name!r}")

    def query(mode: str, requests: list[str]) -> bytes:
        result = subprocess.run(
            ["git", "cat-file", mode], cwd=root, env=offline_git_environment(), timeout=30,
            input=("\n".join(requests) + "\n").encode(), capture_output=True,
        )
        if result.returncode:
            raise ValueError(f"historical inputs unavailable at {commit}, restore complete Git history")
        return result.stdout

    headers = query("--batch-check", [f"{commit}:{name}" for name in names]).splitlines()
    if len(headers) != len(names):
        raise ValueError("incomplete historical file inventory")
    objects = {}
    requests = {}
    for name, header in zip(names, headers):
        match = re.fullmatch(rb"([0-9a-f]{40}) blob ([0-9]+)", header)
        if not match:
            raise ValueError(f"historical blob unavailable: {commit}:{name}")
        oid = match[1].decode()
        size = int(match[2])
        if objects.setdefault(oid, size) != size:
            raise ValueError("inconsistent Git blob sizes")
        requests[name] = oid
    if sum(objects.values()) > max_bytes:
        raise ValueError("historical selection exceeds its byte limit")
    stream = io.BytesIO(query("--batch", list(objects)))
    blobs = {}
    for oid, size in objects.items():
        if stream.readline(128) != f"{oid} blob {size}\n".encode():
            raise ValueError("unexpected historical object or size")
        body = stream.read(size)
        if len(body) != size or stream.read(1) != b"\n" or _blob_id(body) != oid:
            raise ValueError("incomplete or changed historical blob")
        blobs[oid] = body
    if stream.read(1):
        raise ValueError("unexpected trailing Git output")
    return {name: blobs[oid] for name, oid in requests.items()}


def head_files(paths: list[str], *, root: Path = ROOT) -> dict[str, tuple[str, bytes, bool]]:
    """Bind tracked blob IDs, bytes and worktree status to a single local HEAD."""
    def git(*args: str) -> bytes:
        result = subprocess.run(["git", "--literal-pathspecs", *args], cwd=root, capture_output=True,
                                timeout=30, env=offline_git_environment())
        if result.returncode:
            raise ValueError(f"could not inspect local HEAD with git {args[0]}")
        return result.stdout

    revision = git("rev-parse", "--verify", "HEAD").strip()
    files = historical_files(revision.decode("ascii"), paths, root=root)
    status = git("status", "--porcelain=v1", "-z", "--no-renames", "--", *files)
    if status and not status.endswith(b"\0"):
        raise ValueError("incomplete Git status")
    changed = set()
    for entry in status.split(b"\0")[:-1]:
        path = os.fsdecode(entry[3:])
        if entry[2:3] != b" " or path not in files:
            raise ValueError("unexpected path in Git status")
        changed.add(path)
    if git("rev-parse", "--verify", "HEAD").strip() != revision:
        raise ValueError("HEAD changed during artifact inspection")
    return {path: (_blob_id(data), data, path not in changed) for path, data in files.items()}


def historical_bytes(commit: str, path: str, *, root: Path = ROOT) -> bytes:
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("historical custody requires a full lowercase commit SHA")
    relative = PurePosixPath(path)
    if relative.is_absolute() or ".." in relative.parts or not relative.parts:
        raise ValueError(f"invalid historical custody path: {path}")
    result = subprocess.run(
        ["git", "show", f"{commit}:{relative.as_posix()}"], cwd=root,
        capture_output=True, timeout=30,
        # A partial clone must report missing history without fetching or prompting.
        env=offline_git_environment(),
    )
    if result.returncode:
        raise ValueError(
            f"historical input unavailable: {commit}:{path}; "
            "restore complete Git history rather than substituting HEAD bytes"
        )
    return result.stdout


def historical_sha256(commit: str, path: str, *, root: Path = ROOT) -> str:
    return hashlib.sha256(historical_bytes(commit, path, root=root)).hexdigest()


def reviewed_record(root: Path, path: Path, revision: str, *, restore: bool = False,
                    regenerate=None) -> bytes:
    """Check one immutable record. Only an absent destination may be restored."""
    from admission_guard import canonical_access, ordinary
    from projection_files import file_identity, install_file_set

    name = path.relative_to(root).as_posix()
    limit = 16 * 1024 * 1024
    stage = root / "build/.record-restore-incomplete"
    with canonical_access(root, write=restore):
        ordinary(stage)
        if stage.exists():
            raise ValueError(f"inspect interrupted historical restoration at {stage}")
        try:
            saved = historical_files(revision, [name], root=root, max_bytes=limit)[name]
        except subprocess.TimeoutExpired as error:
            raise ValueError(f"timed out reading {name} at {revision}") from error

        def verified():
            if regenerate is not None and regenerate() != saved:
                raise ValueError(f"reconstructed {name} differs from {revision}, preserve the prior decision")
            return {path: saved}

        expected = verified()
        if file_identity(path, limit) is None and restore:
            install_file_set(root, stage, path, expected, verified, create_only=frozenset(expected))
        if not file_identity(path, limit) or path.read_bytes() != saved:
            raise ValueError(f"missing or changed historical record {name} at {revision}")
        return saved
