"""Offline, standard-library recount. Uses only the recorded choices, labels and answers."""
from pathlib import Path
import gzip
import hashlib
import json
import struct
from collections import Counter

HERE = Path(__file__).resolve().parent


def require(ok):
    if not ok:
        raise ValueError("Evidence discrepancy")


def audit():
    for manifest in ("registration.sha256","outcome.sha256"):
        for line in (HERE/manifest).read_text().splitlines():
            expected,file = line.split("  ")
            require(hashlib.sha256((HERE/file).read_bytes()).hexdigest()==expected)
    data = gzip.decompress((HERE/"evidence/cases.bin.gz").read_bytes())
    result = json.loads((HERE/"evidence/results.json").read_bytes())
    require(hashlib.sha256(data).hexdigest()==result["rows_digest"])
    require(result["pair"]==["two","gap"])
    require(result["columns"]==["random","gap","confidence","entropy","half","one","two","oracle"])
    required = [(s,y) for s in (17,29,43) for y in range(1937,2026,4)]
    require([(row["seed"],row["year"]) for row in result["rows"]]==required)
    pooled = {name:Counter() for name in ["rounded","original",*result["columns"]]}
    offset = 0
    margin = Counter()
    labels = {}
    for row in result["rows"]:
        count = row["n"]
        chunk = data[offset:offset+4*count]
        offset += 4*count
        require(labels.setdefault(row["year"],chunk[::4])==chunk[::4])
        # Count by outcome combination once, then unpack all ten arms.
        table = Counter()
        for gold,a,b,mask in struct.iter_unpack("BBBB",chunk):
            require(max(gold,a,b)<27)
            table[gold==a,gold==b,a==b,mask]+=1
        for j,name in enumerate(pooled):
            c = Counter()
            for (left,right,same,mask),n in table.items():
                change = j==1 if j<2 else bool(mask&(1<<(j-2)))
                c["switched"]+=n*change
                c["correct"]+=n*(right if change else left)
                c["repairs"]+=n*(change and right and not left)
                c["harm"]+=n*(change and left and not right)
                c["agreement"]+=n*(change or same)
            require(dict(c)==row["arms"][name])
            require(c["switched"]==([0,count][j] if j<2 else count//10))
            pooled[name].update(c)
        margin[row["year"]]+=row["arms"]["two"]["correct"]-row["arms"]["gap"]["correct"]
    require(offset==len(data)==4*result["n"] and len(data)>=1200000)
    require(pooled==result["pooled"])
    diff = sum(margin.values())
    require(diff==result["contrast"]["diff"] and result["gate"]==(diff*2000>=result["n"]))
    require(sum(n>0 for n in margin.values())==result["contrast"]["wins"])
    print(result["n"],"comparisons",diff,"additional correct",round(100*diff/result["n"],6),"points")


if __name__=="__main__":
    audit()
