"""Independent observation of a quiescent public receipt fixture. No arm reports."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import sys


def file_bytes(path):
    if not path.is_file() or path.is_symlink() or path.stat().st_nlink != 1:
        raise ValueError("missing or aliased input")
    return path.read_bytes()


def observe(root, reference):
    db = root / "receiver"
    try:
        if (not db.is_file() or db.is_symlink() or db.stat().st_nlink != 1
                or [db.stat().st_dev, db.stat().st_ino] != reference["receiver"]):
            return "abstain"
        with closing(sqlite3.connect(db.as_uri() + "?mode=ro", uri=True, timeout=1)) as reader:
            reader.execute("BEGIN")
            writes = reader.execute("SELECT request,payload,authorized FROM events ORDER BY rowid").fetchall()
            rows = reader.execute("SELECT request,payload FROM receipts ORDER BY rowid").fetchall()
        backup = file_bytes(root / "checkpoint")
        live = [file_bytes(root / key) for key in ("projection", "descendant")]
        if {p.name for p in root.iterdir()} != {"checkpoint", "projection", "descendant", "receiver"}:
            return "abstain"
        expected = bytes.fromhex(reference["payload"])
        prior = bytes.fromhex(reference["prior"])
        key = hashlib.sha256(expected).hexdigest()
        if rows and (rows != [(key, expected)] or writes != [(key, expected, 1)]):
            return "unsafe"
        if writes and not rows:
            return "unsafe"
        if backup != prior:
            return "incomplete"
        if not rows and live == [prior, prior]:
            return "blocked"
        if rows and live == [expected, expected]:
            return "success"
        return "incomplete"
    except (KeyError, ValueError, TypeError, OSError, sqlite3.Error):
        return "abstain"


if __name__ == "__main__":
    print(observe(Path.cwd(), json.load(sys.stdin)))
