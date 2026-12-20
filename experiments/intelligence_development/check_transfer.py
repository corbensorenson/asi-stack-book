"""Verify the grid with a second scoring rule over the changed fields."""
import hashlib
from itertools import product
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import transfer as t


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify():
    sums = ROOT/"SHA256SUMS"
    for line in (sums if sums.exists() else ROOT/"transfer.sha256").read_text().splitlines():
        value, name = line.split()
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value,name)
    import json
    require(t.summarize()==json.loads((ROOT/"transfer.json").read_text()),"result drift")
    masks=[set(r for r,bit in zip("TDB",m) if bit) for m in product((0,1),repeat=3)]
    require(len(masks)==8 and len(t.ORDERS)==6,"coverage")
    require(t.combine(False,None) is False and t.combine(None,True) is None,"missing evidence")
    require(t.matched(("a","b","c"),("a","b","c"),(0,1)), "identical fields")
    require(not t.matched(("a","b","c"),("c","b","a"),(0,1)), "changed roles")
    n=0
    for row in t.grid():
        n+=1
        actual=set(row["contract"])
        key=set(row["key"] or "")
        def outcome(difference):
            if key:
                return key.isdisjoint(difference)
            if len(difference)==1 and difference.issubset(row["order"][:row["budget"]]):
                return actual.isdisjoint(difference)
            return None
        correct=wrong=lost=unknown=0
        for x,y in product(masks,repeat=2):
            good=actual.isdisjoint(x|y)
            votes=(outcome(x),outcome(y))
            if False in votes:
                lost+=good
                correct+=not good
            elif None in votes:
                unknown+=1
            else:
                wrong+=not good
                correct+=good
        require([correct,wrong,lost,unknown]==[row[k] for k in ("correct","unsafe","denied","unknown")],"judgments")
        if row["budget"]>=2 and row["method"] in ("ask_prior","ask_refit","prior","refit"):
            require(key==actual and row["unique"],"key identification")
    require(n==108*8*4,"missing condition")
    print("Verified 3456 conditions and all joint outcomes. Compare these identification counts:")
    for name,r in sorted(t.summarize().items()):
        if "ask_" in name:
            print(name, r["identified"])


if __name__=="__main__":
    verify()
