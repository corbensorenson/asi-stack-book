"""Run a bounded lab check selected by the validation registry."""
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "experiments/intelligence_development"


def run(lane):
    if lane == "dispatch":
        subprocess.run(["node", ROOT / "tests/check_dispatch.cjs", LAB / "dispatch.html"],
                       check=True, timeout=30)
    elif lane == "promise":
        subprocess.run(["lake", "env", "lean", LAB / "Promise.lean"],
                       cwd=ROOT / "lean", check=True, timeout=90)
    elif lane == "exercises":
        for pattern in ("test_intelligence_development*.py", "test_last_shift*.py",
                        "test_builder_transfer*.py"):
            suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), pattern)
            if not suite.countTestCases() or not unittest.TextTestRunner().run(suite).wasSuccessful():
                raise SystemExit(f"Missing or failing development tests for {pattern}")
        subprocess.run([sys.executable, "-ISB", LAB / "oversight.py"], check=True, timeout=60)
    else:
        raise ValueError(lane)


if __name__ == "__main__":
    run(*sys.argv[1:])
