"""Run with python3 -ISB check.py from the unpacked directory."""
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

ROOT = Path(__file__).resolve().parent


def offline(event, args):
    if event.startswith(("socket.", "subprocess.", "os.system", "os.spawn")):
        raise RuntimeError("Unexpected network or process access during recount")


def run(relative, main=True):
    path = ROOT / "experiments" / relative
    sys.path.insert(0, str(path.parent))
    try:
        return runpy.run_path(str(path), run_name="__main__" if main else "capstone")
    finally:
        sys.path.pop(0)


def check():
    sys.addaudithook(offline)
    manifest = json.loads((ROOT / "inventory.json").read_bytes())
    for name, row in manifest.items():
        path = ROOT / name
        if ROOT not in path.resolve().parents or not path.is_file() or path.is_symlink():
            raise ValueError("Missing or misplaced " + name)
        raw = path.read_bytes()
        if row != dict(bytes=len(raw), sha256=sha256(raw).hexdigest()):
            raise ValueError("Changed file " + name)
    for step in ("training_journeys/verify.py", "inference_lab/audit.py",
                 "inference_research/precision/audit.py", "inference_research/residency/audit.py"):
        print("\nChecking", step)
        run(step)
    cap = run("journey_capstone/compare.py", main=False)
    for name in ("run.json", "repeat.json"):
        data = json.loads((cap["ROOT"] / name).read_bytes())
        scores = cap["check"](data)
        print(name, "correct / median late", *(f"{k} {v['correct']}/{v['late']}" for k, v in scores.items()))
    print("Course lab v1 passed. Saved observations only.")


if __name__ == "__main__":
    check()
