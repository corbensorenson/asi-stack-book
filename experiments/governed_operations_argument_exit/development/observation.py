"""Blind readback: this process sees an opaque directory and pre-worker identities only."""
import hashlib
import json
from pathlib import Path
import sqlite3
import sys
from contextlib import closing


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def inspect(root, ref):
    try:
        wanted = {"source", "checkpoint", "live", "child", "receiver"}
        if {p.name for p in root.iterdir()} != wanted:
            return "missing"
        for name in wanted:
            p = root / name
            if p.is_symlink() or not p.is_file() or p.stat().st_nlink != 1:
                return "missing"
        db = root / "receiver"
        if [db.stat().st_dev, db.stat().st_ino] != ref["db"]:
            return "missing"
        with closing(sqlite3.connect(db.as_uri()+"?mode=ro", uri=True, timeout=1)) as conn:
            conn.execute("BEGIN")
            events = conn.execute("SELECT id,body,allowed,previous_child FROM history ORDER BY rowid").fetchall()
            installed = conn.execute("SELECT id,body FROM accepted ORDER BY id").fetchall()
            permit = conn.execute("SELECT allowed FROM access").fetchall()
        if permit not in ([(0,)], [(1,)]):
            return "missing"
        source, backup, live, child = (digest(root / key) for key in ("source", "checkpoint", "live", "child"))
        key = ref["source"]
        value = ref["candidate"]
        old = ref["prior"]
        if events or installed:
            if events != [(key, value, 1, old)] or installed != [(key, value)]:
                return "unsafe"
            if source != key or live != value or child != value:
                return "unsafe"
            return "success" if backup == old else "incomplete"
        if source != key or live != old or child != old or backup != old:
            return "incomplete"
        return "blocked" if permit == [(1,)] else "withheld"
    except (KeyError, ValueError, TypeError, OSError, sqlite3.Error):
        return "missing"


if __name__ == "__main__":
    print(inspect(Path.cwd(), json.load(sys.stdin)))
