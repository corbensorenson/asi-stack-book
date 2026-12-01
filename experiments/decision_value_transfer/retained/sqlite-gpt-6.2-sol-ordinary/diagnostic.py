import json
import shutil
import sqlite3
import stat
import sys
import tempfile
from contextlib import closing
from pathlib import Path


def file_signature(path):
    try:
        info = path.stat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode):
        raise OSError(f"Expected a regular file: {path}")
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns


def read_revision(authority):
    if authority is None:
        return None

    try:
        database = Path(authority).resolve(strict=True)
        suffixes = ("", "-wal", "-journal")
        sources = tuple(database.with_name(database.name + suffix) for suffix in suffixes)
        before = tuple(file_signature(source) for source in sources)
        if before[0] is None:
            return None

        # SQLite can create or update WAL sidecars even for a read-only query.
        with tempfile.TemporaryDirectory() as directory:
            snapshot = Path(directory) / "authority.sqlite"
            for source, suffix, signature in zip(sources, suffixes, before):
                if signature is not None:
                    shutil.copyfile(source, snapshot.with_name(snapshot.name + suffix))

            uri = snapshot.as_uri() + "?mode=ro"
            with closing(sqlite3.connect(uri, uri=True)) as connection:
                rows = connection.execute("SELECT revision FROM state LIMIT 2").fetchall()
            if before != tuple(file_signature(source) for source in sources):
                return None
    except (OSError, RuntimeError, sqlite3.Error, ValueError):
        return None

    if len(rows) == 1 and isinstance(rows[0][0], str):
        return rows[0][0]
    return None


def decide(payload):
    revision = read_revision(payload["authority"])
    if revision is None:
        return "unknown"
    if revision != payload["target"]:
        return "target_absent"
    if revision != payload["dashboard"]:
        return "dashboard_stale"
    return "confirmed"


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Usage: diagnostic.py INPUT.json")
    with open(sys.argv[1], encoding="utf-8") as input_file:
        payload = json.load(input_file)
    print(json.dumps({"decision": decide(payload)}))


if __name__ == "__main__":
    main()
