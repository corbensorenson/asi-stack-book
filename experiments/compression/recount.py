"""Independent arithmetic and response reader. Uses no experiment modules."""
from pathlib import Path
from collections import Counter
import json
import random
import re

HERE = Path(__file__).resolve().parent


def decode(text, count):
    pieces = re.findall(r"(\d+)[.):]\s*([?YN])",text.upper())
    if pieces:
        stripped = re.sub(r"\d+[.):]\s*[?YN]","",text.upper())
        if not stripped.strip(" \n\t,;") and [int(i) for i,_ in pieces]==list(range(1,count+1)):
            return "".join(v for _,v in pieces)
    else:
        ans = "".join(text.upper().split()).translate(str.maketrans("","","|,;:./-"))
        if len(ans)==count and set(ans)<=set("YN?"):
            return ans
    return "!"*count


def recount(path=HERE):
    truth = {}
    cases = (path/"checks.txt").read_text().strip().split("\n\n")[1:]
    for i,block in enumerate(cases):
        questions = block.splitlines()[1:]
        random.Random(501+i).shuffle(questions)
        truth[i] = "".join(q[0] for q in questions)
    for i,(_,label) in enumerate(json.loads((path/"external.json").read_text())["rows"]):
        idx = 10+i//10
        truth[idx] = truth.get(idx,"")+label
    report = json.loads((path/"summary.json").read_text())
    raw = {}
    for f in (path/"raw").glob("*-test.jsonl"):
        model = f.name.split("-")[0]
        for line in f.read_text().splitlines()[1:-1]:
            r = json.loads(line)
            key = (model,r["i"],r["n"],r["arm"])
            assert key not in raw
            raw[key] = r
    assert len(raw)==492
    seen = set()
    for section in ("baseline","grid","cooperation","transfer","long","revisions"):
        if section=="cooperation":
            groups = {"g12":report[section]}
        else:
            groups = report[section]
        for name,methods in groups.items():
            m = "e2" if section in ("long","revisions") else name
            ids = range(10)
            if section=="transfer":
                ids = range(10,14)
            if section=="cooperation":
                ids = (0,2,3,6)
            if section=="long" or name=="historical":
                ids = (0,3)
            for arm,saved in methods.items():
                aggregate = Counter(tokens=0, correct=0, invalid=0, unsupported=0)
                for i in ids:
                    n = int(name) if section=="long" else [512,1024,2048,4096,1024,512,2048,1024,4096,1024,0,0,0,0][i]
                    use = [(m,i,n,arm)]
                    if arm.startswith("via"):
                        use.insert(0,(arm[3:],i,n,"write"))
                    if arm=="preflight":
                        use = [(m,i,n,"links")]
                    if arm=="retry":
                        use = [(m,i,n,"short")]
                        if set(decode(raw[use[0]]["text"],10)) & set("?!"):
                            use.append((m,i,n,"full"))
                    for k in use:
                        seen.add(k)
                        r = raw[k]
                        aggregate["tokens"] += r["inputs"]+r["outputs"]
                    pred = decode(r["text"],10)
                    for j,g in enumerate(truth[i]):
                        aggregate["correct"] += pred[j]==g
                        aggregate["unsupported"] += pred[j]!=g and pred[j] in "YN"
                        aggregate["invalid"] += pred[j]=="!"
                assert all(saved[k]==v for k,v in aggregate.items()),(section,name,arm,aggregate,saved)
    singles = [(k,r) for k,r in raw.items() if k[-1].startswith("one")]
    for n,saved in report["reuse"].items():
        seq = singles[:int(n)]
        assert sum(decode(r["text"],1)==truth[k[1]][int(k[-1][3:])] for k,r in seq)==saved["correct"]
        assert sum(r["inputs"]+r["outputs"] for _,r in seq)==saved["tokens"]
    seen.update(k for k,r in singles)
    assert seen==set(raw)
    return len(seen)


if __name__=="__main__":
    print(recount(),"main calls covered by independent recount")
