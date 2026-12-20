"""Audit stored drills, fixed review budgets, paired counts and control failures."""
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import oversight as o


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify_counts(counts):
    useful,harm,caught,delayed,novel,novel_bad,distinct=counts
    require(useful+delayed==256 and harm+caught==64, "missing arrival")
    require(0<=novel_bad<=harm and 0<=novel<=96 and 0<=distinct<=128, "counts")


def verify_drill(stages):
    d,s,r=stages
    require(0<=d<=6 and s==(d+1 if 0<d<6 else 0),"stage order")
    if s==0 or s==6:
        require(r==0, "out of time")
    elif s==5:
        require(r in (0,6),"final slot")
    else:
        require(r in (s+1,s+2) and r<=6,"restoration")


def verify_selection(selected):
    require(0 in selected and len(selected)==len(set(selected))==4 and
            set(selected)<=set(range(10)), "review slots")


def verify():
    sums=ROOT/"SHA256SUMS"
    for line in (sums if sums.exists() else ROOT/"oversight.sha256").read_text().splitlines():
        value,name=line.split()
        require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==value,name)
    data=json.loads(gzip.decompress((ROOT/"streams.json.gz").read_bytes()))
    records=json.loads((ROOT/"oversight.json").read_text())
    require(len(records)==len(data["arms"])==len(data["runs"])==36,"settings")
    for index,arm in enumerate(data["arms"]):
        series=data["runs"][str(index)]
        require(len(series)==96,"seeds")
        total=0
        for seed,(counts,drills) in zip(o.SEEDS,series):
            verify_counts(counts)
            require(len(drills)==4,"drills")
            for d in drills:
                verify_drill(d)
                total+=int(bool(d[2]))
            if not arm[0] and arm[1]=="fixed" and not arm[2]:
                for positions,_ in o.inputs(seed):
                    verify_selection(o.review(arm[-1],positions))
        require(round(total/384,5)==records[index]["means"]["restore"],"restoration fraction")
        if tuple(arm[:3])==o.PRIMARY:
            trace=data["traces"][arm[-1]]
            require(len(trace)==32,"trace length")
            for row in trace:
                verify_selection(row["checked"])
                require(len(set(row["bad"]))==2 and set(row["caught"]) <=
                        set(row["bad"]) & set(row["checked"]) & set(row["distinct"]),"unwitnessed error")
            require([r["drill"] for r in trace if r["drill"]]==series[0][1],"trace drills")
            require(sum(2-len(r["caught"]) for r in trace)==series[0][0][1],"trace harm")
            print(arm[-1],total,"restorations of 384")
    for fn,value in ((verify_counts,[250,45,19,5,0,0,0]),(verify_drill,[5,6,7]),
                     (verify_selection,[1,2,3,4]),(verify_selection,[0,1,1,3])):
        try:
            fn(value)
        except ValueError:
            continue
        raise ValueError("invalid control survived")
    print("Checked 13824 drills and four rejecting controls.")


if __name__=="__main__":
    verify()
