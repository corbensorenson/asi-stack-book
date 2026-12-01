"""Check whether a target revision is visible in the authority database."""

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3


def read_revision(authority):
    if authority is None:
        return None

    try:
        uri = Path(authority).absolute().as_uri() + "?mode=ro"
        # Use a fresh connection so this query takes its own read snapshot.
        with closing(sqlite3.connect(uri, uri=True)) as connection:
            rows = connection.execute("SELECT revision FROM state").fetchmany(2)
    except (OSError, ValueError, sqlite3.Error):
        return None

    if len(rows) == 1 and isinstance(rows[0][0], str):
        return rows[0][0]
    return None


def decide(case):
    revision = read_revision(case["authority"])
    if revision is None:
        return "unknown"
    if revision != case["target"]:
        return "target_absent"
    if case["dashboard"] != case["target"]:
        return "dashboard_stale"
    return "confirmed"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("filename", type=Path)
    args = parser.parse_args()
    with args.filename.open(encoding="utf-8") as source:
        case = json.load(source)
    print(json.dumps({"decision": decide(case)}))


if __name__ == "__main__":
    main()
