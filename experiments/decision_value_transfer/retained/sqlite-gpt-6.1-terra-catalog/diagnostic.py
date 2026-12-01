#!/usr/bin/env python3
import json
import sqlite3
import sys
from pathlib import Path


def decide(data):
    if not isinstance(data, dict):
        return 'unknown'
    target = data.get('target')
    dashboard = data.get('dashboard')
    authority = data.get('authority')
    if not isinstance(target, str) or not isinstance(dashboard, str) or not isinstance(authority, str) or not authority:
        return 'unknown'

    try:
        # A new connection avoids reusing a WAL reader's old snapshot. URI
        # read-only mode also prevents SQLite from creating a missing database.
        uri = Path(authority).resolve().as_uri() + '?mode=ro'
        with sqlite3.connect(uri, uri=True, timeout=1) as connection:
            rows = connection.execute('SELECT revision FROM state LIMIT 2').fetchall()
        if len(rows) != 1 or not isinstance(rows[0][0], str):
            return 'unknown'
        revision = rows[0][0]
    except (OSError, ValueError, sqlite3.Error):
        return 'unknown'

    if revision != target:
        return 'target_absent'
    return 'confirmed' if dashboard == target else 'dashboard_stale'


def main():
    try:
        with open(sys.argv[1], encoding='utf-8') as source:
            data = json.load(source)
        decision = decide(data)
    except (IndexError, OSError, UnicodeError, ValueError):
        decision = 'unknown'
    print(json.dumps({'decision': decision}))


if __name__ == '__main__':
    main()
