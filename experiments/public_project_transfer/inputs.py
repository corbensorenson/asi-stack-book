"""Fetch the same pinned data and upstream documentation for both conditions."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SOURCES = {
    "gsm": ("openai/grade-school-math", "3101c7d5072418e28b9008a6636bde82a006892c",
            "grade_school_math/data/example_model_solutions.jsonl"),
    "boolean": ("suzgunmirac/BIG-Bench-Hard", "9ee07bd481feebf959a6b59d61ea57bdcf30964d",
                "bbh/boolean_expressions.json"),
    "cars": ("vega/vega-datasets", "192178cf90a83fedccbab80c1f067c29cac6a697", "data/cars.json"),
}


def fetch(root):
    records = {}
    for project, (repo, rev, data) in SOURCES.items():
        directory = root / project
        directory.mkdir(parents=True, exist_ok=True)
        records[project] = {}
        for name, source in (("upstream.md", "README.md"), ("data", data)):
            url = f"https://raw.githubusercontent.com/{repo}/{rev}/{source}"
            body = subprocess.check_output(["curl", "-fsSL", "--retry", "2", "--max-time", "30", url])
            (directory / name).write_bytes(body)
            records[project][name] = dict(url=url, sha256=hashlib.sha256(body).hexdigest())
    return records


if __name__ == "__main__":
    print(json.dumps(fetch(Path(sys.argv[1])), indent=2))
