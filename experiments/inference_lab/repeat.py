"""Keep changed run fields once. Verify that the repeat expands to the exact original bytes."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path

from audit import HERE, read, require, sha
from compare import stable


def differences(old, new, path=()):
    if type(old) is dict and type(new) is dict and list(old)==list(new):
        for k in old:
            yield from differences(old[k],new[k],(*path,k))
    elif type(old) is list and type(new) is list and len(old)==len(new):
        for i,(a,b) in enumerate(zip(old,new)):
            yield from differences(a,b,(*path,i))
    elif type(old)!=type(new) or old!=new:
        yield [list(path),new]


def restore(kind, record):
    original = HERE/(kind+"_run.json")
    require(record["base"]==sha(original),"Changed original")
    base = read(original)
    repeat = deepcopy(base)
    for path,value in record["edits"]:
        part = repeat
        for k in path[:-1]:
            part = part[k]
        part[path[-1]] = value
    raw = json.dumps(repeat,indent=2,ensure_ascii=kind=="cpu",allow_nan=False)+"\n"
    require(hashlib.sha256(raw.encode()).hexdigest()==record["second"],"Replay drift")
    require(stable(base)==stable(repeat),"Rerun discrepancy")
    return repeat


def save(out, files):
    packet = {}
    for kind, path in files.items():
        first = HERE/(kind+"_run.json")
        require(not path.samefile(first),"Repeated input file")
        packet[kind] = {"base":sha(first),"second":sha(path),
                        "edits":list(differences(read(first),read(path)))}
        restore(kind,packet[kind])
    with out.open("x") as f:
        json.dump(packet,f,separators=(",",":"),allow_nan=False)
        f.write("\n")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save",type=Path,nargs=3,metavar=("NEW_CPU","NEW_BOARD","OUTPUT"))
    args = parser.parse_args()
    if args.save:
        save(args.save[2],dict(cpu=args.save[0],board=args.save[1]))
    else:
        from audit import board, cpu
        packet = read(HERE/"repeat.json")
        cpu(restore("cpu",packet["cpu"]))
        board(restore("board",packet["board"]))
        print("Both second runs reproduced byte for byte from the original and the recorded changes.")
