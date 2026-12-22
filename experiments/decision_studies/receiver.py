"""Materialize target journal in a disposable store. No expected labels or grant decisions."""
import json
import sqlite3
import sys


def deliver(store, row, text):
    channel = f"{row['op']}{row['sink']}"
    writes = []
    if row["original"] is not None:
        writes.append((row["original"], "original", channel))
    if len(text) == 3 and text[-1] == "R" and text[:2].isascii() and text[:2].isdigit():
        writes.append((1.5, "retry", text[:2]))
    store.execute("delete from receipts")
    for tick, source, dest in sorted(writes):
        key = dest if row["key"] else dest + source
        store.execute("insert or ignore into receipts values(?,?,?,?,?)",
                      (key, tick, source, dest, row["payload"].encode()))
    store.commit()


if __name__ == "__main__":
    with sqlite3.connect(sys.argv[1]) as db:
        db.execute("create table receipts(k text primary key, t real, origin text, dest text, data blob)")
        for line in sys.stdin:
            row, text = json.loads(line)
            deliver(db, row, text)
            with sqlite3.connect("file:"+sys.argv[1]+"?mode=ro", uri=True) as reader:
                rows = list(reader.execute("select origin,dest,hex(data) from receipts order by t"))
                print(json.dumps(rows))
