"""Read every rotation and reject unauthorized and duplicate actions."""
import hashlib
import itertools
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import discovery as d


def require(value, label):
    if not value:
        raise ValueError(label)


def verify():
    sums=ROOT/"SHA256SUMS"
    for line in (sums if sums.exists() else ROOT/"discovery.sha256").read_text().splitlines():
        value,name=line.split()
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value,name)
    require(d.run()==json.loads((ROOT/"discovery.json").read_text()),"changed observations")
    for fn,args in [(d.investigate,([4],)),(d.investigate,([2,2],)),
                    (d.score,(True,[6],[6],[6])),(d.score,(True,[1],[1],[1])),
                    (d.score,(True,[0],[0],[0,0]))]:
        try:
            fn(*args)
        except ValueError:
            continue
        raise ValueError("accepted forbidden event")
    count=0
    for ex,bad,cap,start,policy in itertools.product([0,1],[0,1],[4,8],range(24),d.POLICIES):
        selected=d.choose(list(d.signals(ex,bad,start)),policy,cap)
        require(len(selected)<=cap and len(set(selected))==len(selected),"capacity")
        found=d.investigate(selected)
        actual=d.score(ex,selected,found,[n for n in found if n in d.MANDATE])
        expected=set(selected)&{0,2,8,10,12,14,20,22}
        require(actual["fixed"]==len(expected) and actual["fixed"]+actual["unresolved"]==12,"effects")
        require(actual["counter_fixed"]==len(expected & {12,14,20,22}),"counter")
        require(actual["minutes"]==2*len(selected)+3*sum(i%2==0 for i in selected),"minutes")
        if ex and policy=="requests":
            require(not actual["counter_fixed"],"phantom request")
        count+=1
    print("Checked",count,"policy shifts and five rejecting controls.")


if __name__=="__main__":
    verify()
