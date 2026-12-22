"""Shared execution diagnostics; no domain acceptance rules live here."""

from __future__ import annotations

import errno
import hashlib
import json
from collections.abc import Callable
from contextlib import ExitStack
import importlib.util
import math
import os
from pathlib import Path
import re
import selectors
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time


if __package__:
    from .admission_guard import command_directory, ordinary
else:
    from admission_guard import command_directory, ordinary


GIB = 1024**3


def remove_workspace(work: Path, owned: os.stat_result) -> None:
    def verify():
        ordinary(work)
        if not os.path.samestat(work.lstat(), owned):
            raise ValueError(f"rehearsal directory changed during run: {work}")

    def retry_metadata(operation, name, error):
        # Finder can recreate .DS_Store after the last unlink, before rmdir.
        # Never retry the whole walk or remove unrelated late arrivals.
        path = Path(name)
        if (sys.platform != "darwin" or operation is not os.rmdir
                or getattr(error, "errno", None) != errno.ENOTEMPTY or not path.is_relative_to(work)):
            raise error
        for _ in range(3):
            verify()
            ordinary(path)
            metadata = path / ".DS_Store"
            if list(path.iterdir()) != [metadata] or not stat.S_ISREG(metadata.lstat().st_mode):
                raise error
            metadata.unlink()
            try:
                path.rmdir()
                return
            except OSError as exc:
                if exc.errno != errno.ENOTEMPTY:
                    raise
        raise error

    verify()
    if sys.version_info >= (3, 12):
        shutil.rmtree(work, onexc=retry_metadata)
    else:
        shutil.rmtree(work, onerror=lambda fn, path, info: retry_metadata(fn, path, info[1]))


def budget(work: Path, *extra: Path, incoming: int = 0) -> int:
    """Sample logical bytes including any temporary mirror and planned copy."""
    size = incoming
    if incoming < 0 or incoming > 2 * GIB:
        raise ValueError("planned copy exceeded 2 GiB of working files")
    for root in (work, *extra):
        ordinary(root)
        if shutil.disk_usage(root).free < 4 * GIB + incoming:
            raise ValueError("local rehearsal needs at least 4 GiB free after staging")
        pending = [root]
        while pending:
            directory = pending.pop()
            try:
                if directory.is_symlink():
                    continue
                with os.scandir(directory) as entries:
                    for entry in entries:
                        try:
                            info = entry.stat(follow_symlinks=False)
                        except FileNotFoundError:
                            continue  # Temporary renderer file already gone.
                        if stat.S_ISDIR(info.st_mode):
                            pending.append(Path(entry.path))
                        elif stat.S_ISREG(info.st_mode):
                            # Logical file bytes per path, independent of directory
                            # metadata and link lengths on the host filesystem.
                            size += info.st_size
                            if size > 2 * GIB:
                                raise ValueError("local rehearsal exceeded 2 GiB of working files")
            except FileNotFoundError:
                if directory == root:
                    raise
    return size


# Optional domain observations. Only the runner decides process status.
DETAIL_PREFIX = "ASI_CHECK_DETAIL_V1 "
CHECK_CATEGORIES = {"stale_projection", "invalid_input", "behavioral_failure",
                    "instrument_inadequacy", "review_expired", "missing_dependency"}


def report_check(*, finding: str | None = None, owner: str, action: str = "",
                 rejected: int | None = None, residuals: int | None = None) -> None:
    """Send a single bounded record to the registry log, leaving ordinary CLI output alone."""
    if os.environ.get("ASI_CHECK_REPORTER") != Path(sys.argv[0]).name:
        return
    detail = {"script": Path(sys.argv[0]).name, "finding": finding, "owner": owner,
              "action": action, "rejected": rejected, "residuals": residuals}
    print(DETAIL_PREFIX + json.dumps(detail), file=sys.stderr, flush=True)


def capability_error(name: str) -> str | None:
    if name == "local_git_fixture":
        return None if shutil.which("git") else "Git is required for a disposable local repository"
    if name == "ipv4_loopback":
        import socket
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
                probe.bind(("127.0.0.1", 0))
        except OSError as error:
            return f"cannot bind the local service fixture: {error}"
        return None
    if name == "python":
        return None
    if name == "unix_process_groups":
        return None if os.name == "posix" else "requires Linux or macOS process groups"
    if name.startswith("module:"):
        module = name.split(":", 1)[1]
        try:
            available = importlib.util.find_spec(module) is not None
        except (ImportError, ValueError):
            available = False
        return None if available else f"{sys.executable} cannot import {module}"
    if name.startswith("tool:"):
        tool = name.split(":", 1)[1]
        return None if shutil.which(tool) else f"{tool} is missing from PATH"
    if name.startswith("git:"):
        from repository_custody import GIT_REQUIREMENT, verify_revision
        match = GIT_REQUIREMENT.fullmatch(name)
        if not match:
            return f"unknown capability {name!r}"
        try:
            verify_revision(match[2], tag=match[1])
        except (OSError, ValueError, subprocess.TimeoutExpired) as error:
            return str(error)
        return None
    return f"unknown capability {name!r}"


def identity(root: Path, paths: list[str]) -> dict[str, str]:
    """Exact file inputs only; directory manifests stay with domain owners."""
    result = {}
    for relative in paths:
        path = root / relative
        if path.is_file():
            with path.open("rb") as stream:
                result[relative] = hashlib.file_digest(stream, "sha256").hexdigest()
    return result


def run_directory(root: Path, prefix: str) -> Path:
    """Fresh ignored diagnostics; no existing invocation is overwritten."""
    if not prefix or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in prefix):
        raise ValueError("diagnostic prefix must be a simple lowercase name")
    build = root / "build"
    ordinary(build)
    build.mkdir(exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=prefix + "-", dir=build))


def validator_receipt(root: Path, command: str, *, timeout: float = 120) -> dict:
    """Older receipts use the portable command spelling and merged text-mode output."""
    result = replay_validator(root, command, timeout=timeout, merge=True)
    return {"command": command, "exit_code": 0,
            "output_sha256": hashlib.sha256(result.stdout.encode()).hexdigest()}


def replay_validator(root: Path, command: str, *, timeout: float = 120,
                     merge: bool = False, record_rejection: bool = False) -> subprocess.CompletedProcess[str]:
    """Run a no-argument validator and preserve the caller's output ordering."""
    match = re.fullmatch(r"python3 (scripts/validate_[a-z0-9_]+\.py)", command)
    if not match:
        raise ValueError(f"expected one validator command, got {command!r}")
    return replay_python(root, match[1], [], timeout=timeout, merge=merge, record_rejection=record_rejection)


def replay_python(root: Path, script: str, args: list[str], *, timeout: float,
                  merge: bool = False, record_rejection: bool = False) -> subprocess.CompletedProcess[str]:
    """Use the same supervisor for fixed local builders and saved-output checks."""
    if not re.fullmatch(r"scripts/[a-z0-9_]+\.py", script):
        raise ValueError(f"expected a repository script, got {script!r}")
    command = " ".join(["python3", script, *args])
    directory = run_directory(root, "validator-replay")
    log = directory / ("combined.log" if merge else "stdout.log")
    stderr = None if merge else directory / "stderr.log"
    argv = [sys.executable, "-B", script, *args]
    result = execute_guarded(argv, source_root=root, cwd=root, stderr_log=stderr,
                             log=log, timeout=timeout, max_log_bytes=1024 * 1024)
    if result["status"] != "passed" or result["log_truncated"]:
        reason = result["diagnostic_id"] if result["status"] != "passed" else "incomplete_output"
        (directory / "result.json").write_text(json.dumps(
            {"command": command, "reason": reason, "execution": result}, indent=2
        ) + "\n", encoding="utf-8")
        detail = f"{command} {reason}. Inspect {directory}"
        if not record_rejection or reason != "unit_rejected" or result["log_truncated"]:
            raise RuntimeError(detail)
        # The measured probes explicitly record ordinary nonzero exits.
        print(detail, file=sys.stderr)
    completed = subprocess.CompletedProcess(argv, result["exit_code"], log.read_text(encoding="utf-8"),
                                            stderr.read_text(encoding="utf-8") if stderr else "")
    if result["status"] == "passed":
        log.unlink()
        if stderr:
            stderr.unlink()
        directory.rmdir()
    return completed


class CleanupPending(ValueError):
    """The guardian has not confirmed shutdown. Preserve its working files."""


def wait_for_shutdown(fd: int, *, timeout: float = 6) -> None:
    with selectors.DefaultSelector() as selector:
        selector.register(fd, selectors.EVENT_READ)
        if not selector.select(timeout=timeout) or os.read(fd, 1):
            raise CleanupPending("command shutdown unconfirmed. Inspect the workspace before retrying")


def execute_guarded(command: list[str], *, source_root: Path, cwd: Path, log: Path,
                    timeout: float, max_log_bytes: int = 10 * 1024 * 1024,
                    stderr_log: Path | None = None,
                    environment: dict[str, str] | None = None,
                    write: bool = False,
                    check_resources: Callable[[], None] | None = None) -> dict:
    """Bound capture and bind payload lifetime to this caller's source lease.

    The capture wrapper is independently grouped. EOF on its owner pipe stops
    it; the existing independent guardian then stops the payload group and
    retains the source-root lease until the group is absent. Escaped groups,
    simultaneous wrapper/guardian loss and physical power loss remain outside
    this cooperating-process protocol.
    """
    ordinary(source_root)
    source_root = source_root.resolve()
    cwd = command_directory(source_root, cwd)
    access = ",write=True" if write else ""
    wrapper = ("import os,sys,threading\nfrom pathlib import Path\n"
               f"sys.path.insert(0, {str(Path(__file__).resolve().parent)!r})\n"
               "from admission_guard import run_command\n"
               "def owner_disappeared():\n"
               "    os.read(int(sys.argv[1]),1)\n"
               "    os._exit(125)\n"
               "threading.Thread(target=owner_disappeared,daemon=True).start()\n"
               f"raise SystemExit(run_command(Path(sys.argv[2]),sys.argv[4:],cwd=Path.cwd(),completion_fd=int(sys.argv[3]){access}))\n")
    # A timeout can reap the wrapper while the guardian is still stopping
    # descendants. Wait for its descriptor to close before returning control
    # to a caller that may immediately delete or reuse the workspace.
    start = time.monotonic()
    with ExitStack() as stack:
        done, completion = os.pipe()
        stack.callback(os.close, done)
        stack.callback(wait_for_shutdown, done)
        stack.callback(os.close, completion)
        control, owner = os.pipe()
        stack.callback(os.close, control)
        stack.callback(os.close, owner)
        wrapped = [sys.executable, "-c", wrapper, str(control), str(source_root), str(completion), *command]
        result = execute(wrapped, cwd=cwd, log=log, timeout=timeout,
                         max_log_bytes=max_log_bytes, stderr_log=stderr_log, pass_fds=(control, completion),
                         check_resources=check_resources, environment=environment)
    result.update(duration_seconds=round(time.monotonic() - start, 3),
                  inner_command=command, source_root=str(source_root), command_cwd=str(cwd),
                  lifetime_guard="owner pipe and independent canonical guardian")
    return result


def signal_owned_group(process: subprocess.Popen, sig: int) -> None:
    try:
        os.killpg(process.pid, sig)
    except ProcessLookupError:
        return
    except PermissionError:
        # Darwin's killpg1 filters zombies, then may return EPERM for an
        # existing group with no signalable members. Never ignore EPERM:
        # after the owned leader exits, allow only a bounded zero-signal
        # probe to confirm that the group has actually disappeared (ESRCH).
        # https://github.com/apple-oss-distributions/xnu/blob/main/bsd/kern/kern_sig.c
        if sys.platform != "darwin" or process.poll() is None:
            raise
        deadline = time.monotonic() + 0.5
        while True:
            try:
                os.killpg(process.pid, 0)
            except ProcessLookupError:
                return
            except PermissionError:
                pass
            else:
                raise PermissionError("owned group remains present after signal refusal")
            if time.monotonic() >= deadline:
                raise
            time.sleep(0.01)


def terminate(process: subprocess.Popen) -> None:
    # Kill the group even if its original leader has already exited: a
    # descendant may still hold stdout or continue mutating its workspace.
    for sig in (signal.SIGTERM, signal.SIGKILL):
        signal_owned_group(process, sig)
        if sig == signal.SIGTERM:
            try:
                process.wait(timeout=0.5)
            except subprocess.TimeoutExpired:
                pass
    process.wait(timeout=5)


def open_log(path: Path):
    """Check the opened object before truncating a previous diagnostic."""
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise OSError(f"expected a regular, unshared log file: {path}")
        os.ftruncate(fd, 0)
        return os.fdopen(fd, "wb")
    except BaseException:
        os.close(fd)
        raise


def execute(command: list[str], *, cwd: Path, log: Path, timeout: float,
            max_log_bytes: int = 10 * 1024 * 1024,
            stderr_log: Path | None = None, pass_fds: tuple[int, ...] = (),
            environment: dict[str, str] | None = None,
            reporter: str | None = None, check_resources: Callable[[], None] | None = None) -> dict:
    """Bound time and output. A resource check may raise to stop the owned group."""
    if os.name != "posix":
        raise ValueError("validation execution currently supports Linux and macOS")
    if not math.isfinite(timeout) or timeout <= 0 or not isinstance(max_log_bytes, int) or max_log_bytes <= 0:
        raise ValueError("execution budgets must be positive")
    if stderr_log is not None and stderr_log.resolve() == log.resolve():
        raise ValueError("stdout and stderr logs must be distinct")
    if check_resources is not None:
        check_resources()
    started = time.monotonic()
    log.parent.mkdir(parents=True, exist_ok=True)
    if stderr_log is not None:
        stderr_log.parent.mkdir(parents=True, exist_ok=True)
    process = None
    retained = 0
    channel_bytes = {"stdout": 0, "stderr": 0}
    truncated = False
    status = None
    cleanup_errors = []

    def cleanup() -> None:
        nonlocal status
        if process is None:
            return
        try:
            terminate(process)
        except (OSError, subprocess.TimeoutExpired) as error:
            # A cleanup refusal must retain the unit/log outcome rather than
            # crashing the aggregate or laundering a successful leader exit.
            cleanup_errors.append(f"{type(error).__name__}: {error}")
            status = "failed"

    with ExitStack() as stack, selectors.DefaultSelector() as selector:
        stdout = stack.enter_context(open_log(log))
        streams = {"stdout": stdout}
        if stderr_log is not None:
            streams["stderr"] = stack.enter_context(open_log(stderr_log))
        try:
            # Open both owned logs before spawning. A setup refusal must not
            # leave a child whose lifetime was never brought under cleanup.
            env = os.environ if environment is None else environment
            process = subprocess.Popen(command, cwd=cwd, stdout=subprocess.PIPE,
                                       stderr=subprocess.PIPE if stderr_log is not None else subprocess.STDOUT,
                                       start_new_session=True, pass_fds=pass_fds,
                                       env={**env, "PYTHONDONTWRITEBYTECODE": "1",
                                            **({"ASI_CHECK_REPORTER": reporter} if reporter else {}),
                                            "PATH": str(Path(sys.executable).parent) + os.pathsep + env.get("PATH", "")})
            selector.register(process.stdout, selectors.EVENT_READ, "stdout")
            if process.stderr is not None:
                selector.register(process.stderr, selectors.EVENT_READ, "stderr")
            next_check = started + 2
            while selector.get_map() or process.poll() is None:
                now = time.monotonic()
                if now - started >= timeout:
                    status = "timed_out"
                    break
                if check_resources is not None and now >= next_check:
                    check_resources()
                    next_check = time.monotonic() + 2
                # A process can close both pipes and keep writing to disk.
                wait = min(0.1, timeout - (now - started))
                if not selector.get_map():
                    try:
                        process.wait(timeout=wait if check_resources else timeout - (now - started))
                    except subprocess.TimeoutExpired:
                        pass
                    continue
                for key, _ in selector.select(timeout=wait):
                    chunk = os.read(key.fileobj.fileno(), 65536)
                    if not chunk:
                        selector.unregister(key.fileobj)
                        continue
                    allowed = min(len(chunk), max(0, max_log_bytes - retained))
                    streams[key.data].write(chunk[:allowed])
                    channel_bytes[key.data] += allowed
                    retained += allowed
                    truncated |= allowed < len(chunk)
        except KeyboardInterrupt:
            status = "cancelled"
        finally:
            if process is not None:
                process.stdout.close()
                if process.stderr is not None:
                    process.stderr.close()
            cleanup()
    if check_resources is not None and not cleanup_errors:
        check_resources()
    exit_code = process.returncode if process is not None else None
    return {"status": status or ("passed" if exit_code == 0 else "failed"),
            "exit_code": exit_code, "duration_seconds": round(time.monotonic() - started, 3),
            "log": str(log), "log_bytes": channel_bytes["stdout"], "log_truncated": truncated,
            "command": command, "diagnostic_id": "cleanup_failed" if cleanup_errors else status or ("ok" if exit_code == 0 else "unit_rejected"),
            **({"stderr_log": str(stderr_log), "stderr_log_bytes": channel_bytes["stderr"],
                "retained_log_bytes": retained, "log_budget_scope": "combined stdout and stderr"}
               if stderr_log is not None else {}),
            **({"cleanup_errors": cleanup_errors, "cleanup_confirmed": False} if cleanup_errors else {})}
