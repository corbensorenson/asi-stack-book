import argparse
import json
import shutil
import sqlite3
import stat
import tempfile
from contextlib import closing
from pathlib import Path


def file_version(path):
    try:
        info = path.stat()
    except FileNotFoundError:
        return None
    if not stat.S_ISREG(info.st_mode):
        raise OSError(f"Expected a regular SQLite file: {path}")
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def probe_revision(authority):
    if authority is None:
        return None

    try:
        source = Path(authority).resolve(strict=True)
        # SQLite may write its WAL index even on a read-only connection.
        # Copy the persistent files and let SQLite build its index in private.
        suffixes = ("", "-wal", "-journal")
        files = [source.with_name(source.name + suffix) for suffix in suffixes]
        before = [file_version(path) for path in files]
        if before[0] is None:
            return None

        with tempfile.TemporaryDirectory() as directory:
            snapshot = Path(directory) / source.name
            for path, version in zip(files, before):
                if version is not None:
                    shutil.copyfile(path, snapshot.with_name(path.name))
            if before != [file_version(path) for path in files]:
                return None

            with closing(sqlite3.connect(snapshot.as_uri() + "?mode=ro", uri=True)) as db:
                rows = db.execute("SELECT revision FROM state LIMIT 2").fetchall()
    except (OSError, RuntimeError, sqlite3.Error, TypeError, ValueError):
        return None

    if len(rows) == 1 and isinstance(rows[0][0], str):
        return rows[0][0]
    return None


def diagnose(data):
    revision = probe_revision(data["authority"])
    if revision is None:
        return "unknown"
    if revision != data["target"]:
        return "target_absent"
    if revision != data["dashboard"]:
        return "dashboard_stale"
    return "confirmed"


def main():
    parser = argparse.ArgumentParser(description="Check a target revision at its authority.")
    parser.add_argument("input", type=Path, help="Input JSON file")
    args = parser.parse_args()
    with args.input.open(encoding="utf-8") as input_file:
        data = json.load(input_file)
    print(json.dumps({"decision": diagnose(data)}))


if __name__ == "__main__":
    main()
