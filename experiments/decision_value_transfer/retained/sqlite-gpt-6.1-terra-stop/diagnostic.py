#!/usr/bin/env python3
"""Compare the dashboard with a fresh, read-only authority observation."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys


def decide(data):
    if not isinstance(data, dict):
        return "unknown"
    target = data.get("target")
    dashboard = data.get("dashboard")
    authority = data.get("authority")
    if (not isinstance(target, str) or not isinstance(dashboard, str)
            or not isinstance(data.get("acknowledged"), bool)
            or not isinstance(authority, str) or not authority):
        return "unknown"
    try:
        uri = Path(authority).resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True, timeout=1)) as connection:
            rows = connection.execute("SELECT revision FROM state LIMIT 2").fetchall()
        if len(rows) != 1 or not isinstance(rows[0][0], str):
            return "unknown"
    except (OSError, ValueError, sqlite3.Error):
        return "unknown"
    if rows[0][0] != target:
        return "target_absent"
    return "confirmed" if dashboard == target else "dashboard_stale"


def main():
    try:
        if len(sys.argv) != 2:
            raise ValueError("expected one input filename")
        with open(sys.argv[1], encoding="utf-8") as stream:
            decision = decide(json.load(stream))
    except (OSError, ValueError, TypeError):
        decision = "unknown"
    print(json.dumps({"decision": decision}))


if __name__ == "__main__":
    main()
