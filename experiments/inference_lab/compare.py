"""Compare distinct reruns. Ignore elapsed time in deterministic checks."""
import argparse
from pathlib import Path
from audit import board, cpu, read, require


def stable(record):
    if "arms" in record:
        board(record,verbose=False)
        return {
            "identity":record["inputs"],"eos":record["eos"],
            "cases":[(r["prompt_sha256"],r["ids_sha256"],r["reused"],r["tokens"],
                      r["answer"],r["correct"],r["stop"]) for a in record["arms"] for r in a["rows"]]
        }
    cpu(record,verbose=False)
    return {k:v for k,v in record.items() if k not in ("versions","sweeps_ns")}


def compare(kind, original, rerun):
    require(not original.samefile(rerun),"Choose a new run")
    a, b = read(original), read(rerun)
    require(("arms" in a)==("arms" in b)==(kind=="board"),"Wrong file type")
    require(stable(a)==stable(b),"Deterministic fields changed. Inspect the two records.")
    if kind=="board":
        print("All prompt and token identities, prefix lengths, output IDs, stops and scores agree.")
        for record in (a,b):
            groups = board(record,verbose=False)
            r,s = (groups["confirmation",k] for k in ("fresh","reuse"))
            print("Selected",record["selected"],"confirmation totals in seconds",
                  *(round(sum(x["total_ns"] for x in rows)/1e9,3) for rows in (r,s)),
                  "late",sum(x["late"] for x in r+s))
    else:
        print("Same training losses, traces, errors and outputs. Sweep time checked separately.")


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind",choices=("cpu","board"))
    parser.add_argument("original",type=Path)
    parser.add_argument("rerun",type=Path)
    args = parser.parse_args()
    compare(args.kind,args.original,args.rerun)
