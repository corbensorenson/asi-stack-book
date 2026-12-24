"""Compare locally regenerated records with the published experiment."""

import argparse
import gzip
import json

from audit import PACK, audit, require
from corpus import ROOT
from interference import trial
from panels import panels, VALUE


def deterministic(record):
    result = json.loads(json.dumps(record))
    del result["train_s"], result["scores"]["ms32"], result["scores"]["ms128"]
    return result


def compare(repeat):
    data = json.loads(gzip.decompress(PACK.read_bytes()))
    audit(data)
    gold = {k: "".join(str(a - VALUE) for a in y) for k, (_, y, _) in panels()}
    require(data["gold"] == gold, "labels changed")
    require(data["noise"] == trial(), "interference probe changed")
    cases = []
    for row in data["runs"]:
        if repeat and (row["arm"], row["seed"]) != ("delta", 41):
            continue
        file = (
            ("repeat" if repeat else "runs")
            + "/"
            + row["arm"]
            + "-"
            + str(row["seed"])
            + ".json"
        )
        fresh = json.loads((ROOT / file).read_text())
        require(deterministic(row) == deterministic(fresh), "changed run " + file)
        cases.append([row["arm"], row["seed"], row["weights"]])
    print(
        "Matched all non-timing fields for",
        len(cases),
        "runs, labels and interference controls.",
    )
    if repeat:
        print("Repeated run", cases[0])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--repeat", action="store_true")
    compare(p.parse_args().repeat)
