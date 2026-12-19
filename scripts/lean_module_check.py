"""Compile one Lean source. Keep bounded diagnostics only on failure."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re

if __package__:
    from .validation_runtime import execute_guarded, identity, run_directory
else:
    from validation_runtime import execute_guarded, identity, run_directory


VERSION_SECONDS = 60
COMPILE_SECONDS = 300


class CompilationFailure(AssertionError):
    """A failed toolchain, source identity or compilation check."""


def check_module(root: Path, source: str, *, imports: tuple[str, ...] = ()) -> str | None:
    """Return the failure detail expected by the calling domain validator."""
    try:
        compile_receipt(root, source, imports=imports)
    except CompilationFailure as error:
        return str(error)
    return None


def compile_receipt(root: Path, source: str, *, imports: tuple[str, ...] = (),
                    lake_target: bool = False, merge: bool = False) -> dict:
    """Keep compiler output receipts and named Lake build receipts distinct."""
    for path in (source, *imports):
        if not re.fullmatch(r"AsiStackProofs/[A-Za-z][A-Za-z0-9_]*\.lean", path):
            raise ValueError(f"Expected a direct Lean module path: {path!r}")
    cwd = root / "lean"
    inputs = ["lean/" + path for path in (source, *imports, "lean-toolchain", "lakefile.lean", "lake-manifest.json")]
    before = identity(root, inputs)
    missing = sorted(set(inputs) - before.keys())
    if missing:
        raise CompilationFailure("Missing Lean inputs: " + ", ".join(missing))
    pin = (cwd / "lean-toolchain").read_text(encoding="utf-8").strip()
    match = re.fullmatch(r"leanprover/lean4:v(\d+\.\d+\.\d+(?:-rc[0-9]+)?)", pin)
    if not match:
        raise CompilationFailure(f"Unrecognized Lean toolchain pin: {pin!r}")

    directory = run_directory(root, "lean-module")
    steps = []
    plan = [("version", ["lake", "env", "lean", "--version"], VERSION_SECONDS, 8192)]
    if imports and not lake_target:
        targets = [path.removesuffix(".lean").replace("/", ".") for path in imports]
        plan.append(("imports", ["lake", "build", *targets], COMPILE_SECONDS, 1024 * 1024))
    # Lake builds imports itself for a named target. A direct Lean invocation
    # needs its imports built separately in a cold checkout.
    compiler = (["lake", "build", source.removesuffix(".lean").replace("/", ".")]
                if lake_target else ["lake", "env", "lean", source])
    plan.append(("compiler", compiler, COMPILE_SECONDS, 1024 * 1024))
    stderr = directory / "compiler.stderr"
    for label, command, seconds, cap in plan:
        log = directory / f"{label}.log"
        result = execute_guarded(
            command, source_root=root, cwd=cwd, stderr_log=stderr if label == "compiler" and not merge else None,
            log=log, timeout=seconds, max_log_bytes=cap,
        )
        steps.append(result)
        reason = None
        if result["status"] != "passed":
            reason = result["diagnostic_id"]
        elif result["log_truncated"]:
            reason = "incomplete_output"
        elif label == "version":
            version = log.read_text(encoding="utf-8", errors="replace")
            if not re.search(
                    rf"^Lean \(version {re.escape(match[1])}(?:,|\))", version, re.M):
                reason = "compiler_version_mismatch"
        if reason is None and before != identity(root, inputs):
            reason = "changed_lean_inputs"
        if reason:
            diagnostic = {"source": source, "pin": pin, "inputs": before, "failed_step": label,
                          "diagnostic_id": reason, "steps": steps}
            (directory / "result.json").write_text(json.dumps(diagnostic, indent=2) + "\n", encoding="utf-8")
            raise CompilationFailure(f"{source} {label} {reason}. Inspect {directory}")

    # Historical validators used either STDOUT redirection or two pipes.
    # Keep the order of their recorded output, including warnings.
    output = (directory / "compiler.log").read_text(encoding="utf-8")
    if not merge:
        output += stderr.read_text(encoding="utf-8")
        stderr.unlink()
    # Never sweep the parent, prior failures or unexpected files.
    for label, *_ in plan:
        (directory / f"{label}.log").unlink()
    directory.rmdir()
    if lake_target:
        # Progress output varies between cold and warm Lake caches.
        return {"command": " ".join(compiler), "exit_code": 0, "source_sha256": before["lean/" + source]}
    return {"command": " ".join(compiler), "exit_code": 0,
            "output_sha256": hashlib.sha256(output.encode()).hexdigest()}
