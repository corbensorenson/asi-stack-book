"""Run from the extracted practice kit with python3 -ISB replay.py."""
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    for line in (ROOT/"practice.sha256" if (ROOT/"practice.sha256").exists() else ROOT/"SHA256SUMS").read_text().splitlines():
        digest, name = line.split()
        source = ROOT/name
        if not source.exists() and name in ("run.json", "repeat.json", "journeys.py"):
            directory = "training_journeys" if name == "journeys.py" else "journey_capstone"
            source = ROOT.parent/directory/name
        if sha256(source.read_bytes()).hexdigest() != digest:
            raise ValueError("Check the original copy of " + name)
    for exercise in ("booking_probe", "practice", "intake_probe", "rail_probe", "reuse_probe", "counterexamples"):
        print("\n", exercise, flush=True)
        subprocess.run([sys.executable, "-ISB", exercise+".py"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
