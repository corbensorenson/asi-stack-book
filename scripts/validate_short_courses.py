"""Check the coupled courses without model weights or a tensor runtime."""

import argparse
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, help="also require both rendered courses and the Reader")
    args = parser.parse_args()
    env = os.environ.copy()
    for key in ("TRAINING_SITE", "INFERENCE_SITE"):
        env.pop(key, None)
        if args.site:
            env[key] = str(args.site.resolve(strict=True))
    for folder, names in (
        ("tests", ["test_learning_investigations", "test_training_course", "test_inference_course",
                   "test_inference_research", "test_inference_timing", "test_journey_capstone"]),
        ("experiments/training_journeys", ["test_lab.Data", "test_lab.Lessons"]),
        ("experiments/inference_lab", ["test_lab.Archive"]),
    ):
        subprocess.run([sys.executable, "-B", "-m", "unittest", *names],
                       cwd=ROOT / folder, env=env, check=True, timeout=35)
    subprocess.run([sys.executable, "-ISB", "learning.py"], cwd=ROOT / "experiments/course_lab",
                   check=True, timeout=15)
    subprocess.run([sys.executable, "-ISB", "compare.py"], cwd=ROOT / "experiments/journey_capstone",
                   env=env, check=True, timeout=15)
    subprocess.run([sys.executable, "-B", str(ROOT / "scripts/course_lab.py")],
                   cwd=ROOT, env=env, check=True, timeout=35)
    print("Course sources, archived results and rejection controls passed."
          + (" Rendered course links passed." if args.site else ""))


if __name__ == "__main__":
    main()
