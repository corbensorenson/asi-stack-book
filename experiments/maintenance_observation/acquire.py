"""One offline selection per authored fixture. No download, tuning or fallback."""
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns as clock

ROOT = Path(__file__).resolve().parent
SELECT = ROOT.parent / "governed_operations_argument_exit/development/block/select_operation.py"
PLAN = ROOT / "write_screen.json"
OUTPUT = ROOT / "selections.jsonl"


def acquire():
    cases = json.loads(PLAN.read_bytes())["cases"]
    with OUTPUT.open("x") as stream:
        for i, (_, prompt) in enumerate(cases):
            if shutil.disk_usage(ROOT).free < 8 * 1024**3:
                raise RuntimeError("Insufficient disk headroom")
            with TemporaryDirectory() as tmp:
                start = clock()
                proc = subprocess.run([sys.executable, "-I", "-B", SELECT], cwd=tmp, input=prompt,
                                      capture_output=True, text=True, timeout=240, check=True)
                row = dict(id=i, elapsed_ns=clock()-start, plan=sha256(PLAN.read_bytes()).hexdigest(),
                           **json.loads(proc.stdout))
            print(json.dumps(row, sort_keys=True), file=stream, flush=True)
            os.fsync(stream.fileno())
            print(i, row["output"].strip(), flush=True)


if __name__ == "__main__":
    acquire()
