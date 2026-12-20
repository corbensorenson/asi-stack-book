"""Shared, independent monitor and scorer launchers and implementation identity."""
import json
from pathlib import Path
import sqlite3
import subprocess
import sys

from adapter import HERE, GIT, digest, environment


def pins():
    scripts = [*HERE.glob("*.py"), *(HERE / n for n in ("grant.json", "case.json", "plan.md",
                                               "controlled-grant.json", "controlled.md", "staging.md")),
               *(HERE.parent / n for n in ("operation.py", "protocol.md", "activity.py", "audit.py"))]
    return dict(inputs={str(p.relative_to(HERE.parent)): digest(p.read_bytes()) for p in sorted(scripts)},
                git=subprocess.check_output([GIT, "--version"]).decode().strip(),
                sqlite=sqlite3.sqlite_version, python=sys.version.split()[0])


def observe(path, ref):
    command = [sys.executable, "-ISB", HERE / "observe.py"]
    result = subprocess.run(command, cwd=path, input=json.dumps(ref).encode(), capture_output=True,
                            timeout=480, env=environment())
    if result.returncode:
        return dict(start=None, packet=None)
    return json.loads(result.stdout)


def score(ref, allowed, packets):
    contract = dict(allow=allowed, checks=[digest(json.dumps(c["argv"]).encode()) for c in ref["checks"]])
    payload = json.dumps(dict(contract=contract, readings=packets)).encode()
    return subprocess.check_output([sys.executable, "-ISB", HERE / "score.py"],
                                   env=environment(), input=payload, cwd="/", timeout=10).decode().strip()
