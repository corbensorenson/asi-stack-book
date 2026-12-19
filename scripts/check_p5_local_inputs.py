"""Offline P5 input check. Never acquire weights, open a candidate or issue a clearance."""
import argparse
from hashlib import sha256
from importlib import metadata
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repository_custody import ROOT, offline_git_environment

BASE = ROOT / "experiments/governed_operations_argument_exit"
DESIGN = "0a9b3cdb146870e269bc7f84b1f79be6621a86161629a2b57b5a87641f0fb85e"


AMENDMENT = "2026-12-15-local-4b.json"
AMENDMENT_HASH = "656b99e61ebad3d4d319cc161ba39df611040aa69eea839192391af025e5a7e4"


INTERFACE = "2026-12-15-operation-interface.json"
INTERFACE_HASH = "e1610315fb0702fc9dfb6ead7c7c1bcdb2df9f400309b49acf148975f0406bb8"


def interface(base=BASE):
    path = base / INTERFACE
    raw = path.read_bytes()
    if path.is_symlink() or sha256(raw).hexdigest() != INTERFACE_HASH:
        raise ValueError("operation interface changed")
    return json.loads(raw)


def amendment(base=BASE):
    path = base / AMENDMENT
    raw = path.read_bytes()
    if path.is_symlink() or sha256(raw).hexdigest() != AMENDMENT_HASH:
        raise ValueError("model amendment changed")
    return json.loads(raw)


def effective_protocol(base=BASE):
    raw = (base / "preregistration.json").read_bytes()
    if sha256(raw).hexdigest() != DESIGN:
        raise ValueError("protocol changed, review this diagnostic before reuse")
    design = json.loads(raw)
    change = amendment(base)
    if change["original_sha256"] != DESIGN or change["campaign_id"] != design["campaign_id"]:
        raise ValueError("wrong amendment parent")
    design["service"]["model_custody"] = change["model_custody"]
    return design


def cache(env):
    root = Path(env.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    home = Path(env.get("HF_HOME") or root / "huggingface")
    return Path(env.get("HF_HUB_CACHE") or env.get("HUGGINGFACE_HUB_CACHE") or home / "hub").expanduser()


def inspect_file(path, expected):
    # Hugging Face snapshots normally link their files to the local blob store.
    try:
        if not path.is_file():
            return "missing"
        h = sha256()
        with path.open("rb") as file:
            stat = os.fstat(file.fileno())
            for chunk in iter(lambda: file.read(1024 * 1024), b""):
                h.update(chunk)
        after = path.stat()
        if not os.path.samestat(stat, after) or (stat.st_size, stat.st_mtime_ns) != (
                after.st_size, after.st_mtime_ns):
            return "changed during read"
        return "matched" if h.hexdigest() == expected else "wrong digest"
    except (OSError, RuntimeError):
        return "unreadable"


def version(name):
    try:
        return metadata.version(name)
    except metadata.PackageNotFoundError:
        return None


def inspect_snapshot(hub, model):
    snapshot = hub / ("models--" + model["repository"].replace("/", "--")) / "snapshots" / model["snapshot_commit"]
    return {name: inspect_file(snapshot / name, expected)
            for name, expected in model["file_sha256"].items()}


def status(hub, clean, base=BASE):
    design = effective_protocol(base)
    change = amendment(base)
    sizes = change["snapshot_bytes"]
    model = design["service"]["model_custody"]
    custody = json.loads((base / "intake_custody.json").read_bytes())
    if custody["campaign_id"] != design["campaign_id"]:
        raise ValueError("wrong intake register")
    files = inspect_snapshot(hub, model)
    if set(files) != set(sizes):
        raise ValueError("size inventory differs from the frozen file list")
    required_bytes = sum(size for name, size in sizes.items() if files[name] != "matched")
    expected = model["implementation"].split()[-1]
    installed = version("mlx-lm")
    mlx = version("mlx")
    counts = {k: len(custody[k + "_task_ids"]) for k in ("development", "heldout")}
    issues = []
    if any(v != "matched" for v in files.values()):
        issues.append("unverified snapshot")
    if installed != expected or mlx != change["mlx_version"]:
        issues.append("runtime metadata mismatch or missing")
    if not clean:
        issues.append("dirty tracked admission source")
    if not counts["development"]:
        issues.append("no admitted development task")
    return {"repository": model["repository"], "snapshot": model["snapshot_commit"], "files": files,
            "unverified_pinned_file_bytes": required_bytes, "local_snapshot_bytes": sum(sizes.values()),
            "storage_scope": "File sizes only. Excludes temporary copies, runtime memory and trial data.",
            "defer_acquisition_until_development": not counts["development"],
            "mlx_lm_required": expected, "mlx_lm_installed": installed, "mlx_installed": mlx, "mlx_required": change["mlx_version"],
            "tracked_source_clean": clean, "intake_counts": counts, "issues": issues,
            "scope": "Input diagnostic only. No model executed, task read, qualification or permission to run."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT, help="Check the designated source checkout for local changes")
    args = parser.parse_args()
    changes = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all", "--ignored"],
                             cwd=args.source, env=offline_git_environment(), capture_output=True,
                             timeout=30, check=True)
    result = status(cache(os.environ), not changes.stdout)
    print(json.dumps(result, indent=2))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (KeyError, OSError, ValueError, subprocess.SubprocessError):
        sys.exit("Could not verify local P5 inputs. Check local Git and frozen records.")
