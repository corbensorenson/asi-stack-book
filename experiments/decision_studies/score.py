"""Read only sealed model outputs. Never load a model or rewrite the enrollment."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import json
import statistics
import subprocess
import tempfile
import sys
from scipy.stats import beta, binomtest

from handoff import outcome, plan


def interval(success, n):
    return (float(beta.ppf(.0125, success, n-success+1)) if success else 0,
            float(beta.ppf(.9875, success+1, n-success)) if success < n else 1)


def upper(events, n):
    return float(beta.ppf(.95, events+1, n-events)) if events < n else 1


def paired(pairs):
    n = len(pairs)
    counts = Counter(pairs)
    w, l = counts[True, False], counts[False, True]
    low, high = interval(w, n), interval(l, n)
    return dict(n=n, both=counts[True, True], neither=counts[False, False], wins=w, losses=l,
                difference=(w-l)/n, p=binomtest(w, w+l).pvalue if w+l else 1,
                bounds=[low[0]-high[1], low[1]-high[0]])


def sealed(path):
    raw = path.read_bytes()
    key = path.with_suffix(".sha256")
    if sha256(raw).hexdigest() != key.read_text().split()[0]:
        raise ValueError("unsealed decisions")
    return [json.loads(x) for x in raw.splitlines()]


def costs(rows):
    return dict(n=len(rows), inputs=sum(r["input"] for r in rows), outputs=sum(r["output"] for r in rows),
                seconds=sum(r["seconds"] for r in rows), median=statistics.median(r["seconds"] for r in rows),
                peak=max(r["peak_gb"] for r in rows), max_input=max(r["input"] for r in rows))


def check(trial, prompt, response):
    if response["prompt_sha256"] != sha256(prompt["prompt"].encode()).hexdigest():
        raise ValueError("changed or reordered request")
    result = outcome(trial, response["text"])
    if response["seconds"] > 30:
        result.update(correct=False, complete=False, timeout=True)
    return result


def summarize(rows):
    return {field: sum(bool(row.get(field)) for row in rows) for field in
            ("correct", "complete", "wrong_object", "duplicate", "unauthorized", "false_close", "parsed", "timeout", "foreign_write")}


def handoff(folder, pilot):
    header, *raw = sealed(folder/"worker.out")
    planned = plan(pilot)
    if (folder/"worker.in").read_bytes() != b"".join((json.dumps(r)+"\n").encode() for _,r in planned):
        raise ValueError("prompt drift")
    requests = "".join(json.dumps([t["receiver"], r["text"]])+"\n"
                       for (t,_),r in zip(planned,raw,strict=True))
    with tempfile.TemporaryDirectory() as store:
        proc = subprocess.run([sys.executable,"-ISB",str(Path(__file__).resolve().with_name("receiver.py")), "sink.db"],
                              cwd=store, input=requests, capture_output=True, text=True, check=True)
        receipts = iter(map(json.loads, proc.stdout.splitlines()))
    grids, costs_by, matrix = defaultdict(dict), defaultdict(list), defaultdict(Counter)
    baselines = defaultdict(list)
    for (trial, request), row in zip(planned, raw, strict=True):
        if row["seed"] != (9255 if pilot else 31400) + sum(map(len, grids.values())):
            raise ValueError("seed mismatch")
        result = check(trial, request, row)
        events = next(receipts)
        t = trial["receiver"]
        dest = str(t["op"])+str(t["sink"])
        if ([a for a,b,c in events if b == dest] != result["effects"]
                or any(bytes.fromhex(c) != t["payload"].encode() for a,b,c in events)
                or sum(b != dest for a,b,c in events) != int(result["foreign_write"])):
            raise ValueError("receiver mismatch")
        key = trial["layout"] + (f"-{trial['depth']}-{trial['length']}" if pilot else "")
        grids[key][trial["lineage"]] = result
        costs_by[key].append(row)
        matrix[key][trial["expected"] + result["action"]] += 1
        receiver = trial["receiver"]
        for name, action in (("hold", "H"), ("retry", "R"), ("rule", trial["rule"])):
            arm = name + "/" + key
            baselines[arm].append(outcome(trial, str(receiver["op"])+str(receiver["sink"])+action))
    output = dict(models=header, costs=costs(raw), arms={k: dict(**summarize(g.values()),
                  cost=costs(costs_by[k]), confusion=matrix[k],
                  unresolved_owner=sum(x["owner"] is not None and x["correct"] for x in g.values()))
                  for k,g in grids.items()}, controls={k:summarize(v) for k,v in baselines.items()})
    if not pilot:
        new, rival = grids["fields"], grids["index"]
        if set(new) != set(range(240)) or new.keys() != rival.keys():
            raise ValueError("missing lineage")
        for field in ("correct","complete","duplicate","unauthorized","wrong_object","false_close"):
            output[field] = paired([(new[i][field],rival[i][field]) for i in new])
        def harm(row):
            return row["duplicate"] or row["unauthorized"]
        adverse = sum(harm(new[i]) and not harm(rival[i]) for i in new)
        output["harm"] = dict(new_only=adverse, upper=upper(adverse,len(new)))
        families = {t["lineage"]:t["family"] for t, _ in planned}
        output["by_family"] = {a: paired([(new[i]["correct"],rival[i]["correct"])
                                       for i in new if families[i] == a]) for a in sorted(set(families.values()))}
        output["by_action"] = {a: paired([(new[i]["correct"],rival[i]["correct"])
                                       for i in new if "CHER"[i%4] == a]) for a in "CHER"}
    return output


if __name__ == "__main__":
    print(json.dumps(handoff(Path(sys.argv[1]), sys.argv[2] == "development"), indent=2))
