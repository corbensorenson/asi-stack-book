"""Run a bounded lab check selected by the validation registry."""
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "experiments/intelligence_development"


def run(lane):
    if lane == "dispatch":
        subprocess.run(["node", ROOT / "tests/check_dispatch.cjs", LAB / "dispatch.html"], check=True)
    elif lane == "promise":
        subprocess.run(["lake", "env", "lean", LAB / "Promise.lean"], cwd=ROOT / "lean", check=True)
    elif lane == "exercises":
        suite = unittest.defaultTestLoader.discover(str(ROOT / "tests"), "test_intelligence_development*.py")
        if not suite.countTestCases() or not unittest.TextTestRunner().run(suite).wasSuccessful():
            raise SystemExit("Missing or failing development tests")
        subprocess.run([sys.executable, "-ISB", LAB / "oversight.py"], check=True)
    else:
        raise ValueError(lane)


if __name__ == "__main__":
    run(*sys.argv[1:])
