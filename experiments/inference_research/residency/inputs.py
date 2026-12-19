"""Bounded retrieval and split. Only the development portion is decoded by default."""
from pathlib import Path
import hashlib
import json
import re
import sys
import urllib.request

REV = "5370adc8975ad6971fc1fa35938d3ae5beef39e8"
ROOT = f"https://raw.githubusercontent.com/kvcache-ai/Mooncake/{REV}/FAST25-release/traces/"
FILES = {
    "synthetic": (1136313, "e4838049c0dcfc358a5f24ab08251279475cba94",3993),
    "conversation": (3029533, "5a371794b81d7fc7487ec8a02a2c631bcc7fbdf8",12031),
    "toolagent": (4415857, "b765599d1e0828b37f68d481563c385d3c11de54",23608)
}


def check(ok, why):
    if not ok:
        raise ValueError(why)


def raw(folder, name):
    size, blob, n = FILES[name]
    remote = name+"_trace.jsonl"
    path = folder / remote
    if path.exists():
        check(path.stat().st_size==size, "size")
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(ROOT+remote, timeout=45) as f:
            data = f.read(size+1)
    check(len(data)==size and hashlib.sha1(f"blob {size}\0".encode()+data).hexdigest()==blob, "blob")
    if not path.exists():
        with path.open("xb") as f:
            f.write(data)
    lines = data.splitlines()
    check(len(lines)==n, "count")
    return lines


def selected(folder, segment):
    name = "conversation" if segment=="dev" else segment
    lines = raw(folder, name)
    def clock(i):
        return int(re.search(rb'"timestamp"\s*:\s*(\d+)',lines[i])[1])
    order = sorted(range(len(lines)), key=clock)
    if name=="conversation":
        order = order[:5000] if segment=="dev" else order[5000:]
    for i in order:
        x = json.loads(lines[i])
        length, ids = x["input_length"], x["hash_ids"]
        check(type(x["timestamp"])==int and x["timestamp"]==clock(i), "timestamp")
        check(type(length)==int and length>=0 and all(type(v)==int for v in ids), "fields")
        count = max(0,(length-1)//512)
        check(len(ids)>=count, f"missing blocks at line {i+1}")
        yield i+1, clock(i), tuple(ids[:count])


if __name__=="__main__":
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True)
    for name in ("synthetic","dev"):
        rows = list(selected(folder,name))
        print(name,len(rows),sum(len(r[2]) for r in rows),"eligible blocks")
