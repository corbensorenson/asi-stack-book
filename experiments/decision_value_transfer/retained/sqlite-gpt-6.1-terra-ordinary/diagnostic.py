import json
import os
from pathlib import Path
import shutil
import sqlite3
import sys
import tempfile


def file_state(path):
    try:
        stat = os.stat(path)
    except FileNotFoundError:
        return None
    return (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)


def authority_revision(filename):
    if not isinstance(filename, str) or not filename:
        return None
    database = Path(filename).absolute()
    wal = Path(str(database) + '-wal')
    try:
        before = (file_state(database), file_state(wal))
        if before[0] is None:
            return None
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory) / 'authority.sqlite'
            shutil.copyfile(database, copy)
            if before[1] is not None:
                shutil.copyfile(wal, str(copy) + '-wal')
            after = (file_state(database), file_state(wal))
            if before != after:
                return None
            connection = sqlite3.connect(copy.as_uri() + '?mode=ro', uri=True)
            try:
                rows = connection.execute('SELECT revision FROM state LIMIT 2').fetchall()
            finally:
                connection.close()
            if len(rows) != 1 or not isinstance(rows[0][0], str):
                return None
            return rows[0][0]
    except (OSError, sqlite3.Error, ValueError):
        return None


def main():
    with open(sys.argv[1], encoding='utf-8') as source:
        data = json.load(source)
    revision = authority_revision(data.get('authority'))
    if revision is None:
        decision = 'unknown'
    elif revision != data['target']:
        decision = 'target_absent'
    elif data['dashboard'] != data['target']:
        decision = 'dashboard_stale'
    else:
        decision = 'confirmed'
    print(json.dumps({'decision': decision}))


if __name__ == '__main__':
    main()
