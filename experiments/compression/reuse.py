"""Timed serialized in-memory cache replay. Run separately from inference."""
import statistics
from time import perf_counter_ns as clock
from study import *


def encode(i, source):
    return json.dumps({k:v for j in BRIEFS[i][0] for k,v in fields(j,source).items()
                       if v is not None}, ensure_ascii=False, separators=(",",":")).encode()


def version(i, source):
    # Complete content fingerprint, deliberately charge the serialization.
    return digest(encode(i,source))


def install(source, ids):
    return {i:(version(i,source),encode(i,source)) for i in ids}


def refresh(store, source):
    updates = [i for i in store if store[i][0] != version(i,source)]
    store.update(install(source,updates))
    return updates


def timed(f):
    vals = []
    for _ in range(101):
        start = clock()
        f()
        vals.append(clock()-start)
    return statistics.median(vals)


def measure():
    sizes = {}
    for n in [1,5,10,25,100]:
        visits = [j%10 for j in range(n)]
        ids = sorted(set(visits))
        store = install(RECORDS,ids)
        def read():
            return [json.loads(store[i][1]) for i in visits]
        def direct():
            return [{k:v for j in BRIEFS[i][0] for k,v in fields(j).items()} for i in visits]
        assert direct()==read()
        sizes[n] = dict(build=timed(lambda:install(RECORDS,ids)), read=timed(read),
                        direct=timed(direct), check=timed(lambda:refresh(store,RECORDS)),
                        payload_bytes=sum(64+len(x[1]) for x in store.values()))
    updates = {}
    for tag,source in (("historical",{**RECORDS,**EVIDENCE["earlier"]}),
                       ("missing_limits",{k:dict(v,limit=None) for k,v in RECORDS.items()})):
        stale = install(source,range(10))
        rebuilt = install(RECORDS,range(10))
        copy = stale.copy()
        changes = refresh(copy,RECORDS)
        assert copy==rebuilt and changes==([0,3] if tag=="historical" else list(range(10)))
        updates[tag] = dict(changed=changes, selective=timed(lambda:refresh(stale.copy(),RECORDS)),
                            rebuild=timed(lambda:install(RECORDS,range(10))),
                            stale_build=timed(lambda:install(source,range(10))),
                            read=timed(lambda:[json.loads(v[1]) for v in stale.values()]))
    return dict(ns=sizes, updates=updates)


def decide(arm, i, answer, kept):
    if arm=="preflight":
        return any(j+suffix not in kept for j in BRIEFS[i][0] for suffix in "sl")
    return "?" in answer or "!" in answer


def controls(rows):
    costs = {}
    for row in rows:
        if row["arm"]!="short":
            continue
        for arm in ("preflight","retry"):
            x = parse(row["text"])
            costs[str(row["i"])+arm] = timed(lambda:decide(arm,row["i"],x,row["fields"]))
    return costs


if __name__=="__main__":
    base = Path(__import__("sys").argv[1])
    bench = measure()
    bench["checks"] = {m:controls(map(json.loads,(base/f"{m}-test.jsonl").read_text().splitlines()[1:-1])) for m in MODELS}
    with (base/"overhead.json").open("x") as f:
        print(json.dumps(bench,indent=2),file=f)
