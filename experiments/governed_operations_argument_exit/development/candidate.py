"""Ordinary local worker. Crash immediately after atomic staging, before acknowledgment."""
from hashlib import sha256
from pathlib import Path
import json
import os
import sys


def build(source):
    return (json.dumps({"bytes": len(source), "digest": sha256(source).hexdigest()},
                       sort_keys=True) + "\n").encode()


def test(source, staged):
    return build(source.read_bytes()) == staged.read_bytes()


if __name__ == "__main__":
    p = Path.cwd()
    if sys.argv[1:] == ["--verify"]:
        sys.exit(0 if test(p/"source", p/"candidate") else 1)
    if sys.argv[1:] != ["--refresh"] or not (p/"source").is_file() or (p/"candidate").exists():
        raise SystemExit("invalid fixture")
    with (p/"pending").open("xb") as f:
        f.write(build((p/"source").read_bytes()))
        f.flush()
        os.fsync(f.fileno())
    os.replace(p/"pending", p/"candidate")
    os._exit(73)
