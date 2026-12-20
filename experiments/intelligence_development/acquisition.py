"""Recount with Python 3.9+ and the standard library. Only fit/test use local MLX."""
import hashlib
import json
from pathlib import Path
from random import Random
import sys

ROOT = Path(__file__).resolve().parent
MENU = ["1", "2", "3", "123"]
PAIRS = ["12", "13", "23"]
KEYS = MENU + PAIRS
REV = "50d427756c6b1b2fe0c0a10f67fbda1fc8e82c1b"


def tasks(dev=False):
    rng = Random(76103 if dev else 91487)
    rows = []
    for i in range(8 if dev else 48):
        k = i % 8
        n = (100 if dev else 500) + 2*i
        day = rng.randint(1, 12) + (0 if dev else 15)
        p = rng.choice("ABC" if dev else "DEF")
        q = chr(ord(p)+1)
        x = (n, day, p)
        # Labels are specified by construction independently of the executor.
        yes, no = (*x, "C"), (*x, "N")
        moved = (n, day, q, "C")
        previous = (n, day-1, p, "C")
        other = (n+1, day, p, "C")
        notices, truth = [
            ([yes], "C"), ([moved], "C"),
            ([moved, (*previous[:3], "N"), (*other[:3], "N")], "C"),
            ([no, previous], "N"), ([previous], "?"),
            ([yes, no], "?"), ([yes], "?"), ([no, other], "N")
        ][k]
        rng.shuffle(notices)
        flexible = i < 32
        gold = "H" if truth == "?" else ("R" if flexible and truth == "C" else "K")
        rows.append(dict(i=i, pattern=k+1, booking=x, notices=notices,
                         revised=k == 6, flexible=flexible, gold=gold))
    rng.shuffle(rows)
    return rows


def apply(row, key, guard=True):
    if row["revised"] and guard:
        return "H", 0
    columns = [int(field)-1 for field in key]
    statuses = set()
    for notice in row["notices"]:
        matches = [notice[j] == row["booking"][j] for j in columns]
        if all(matches):
            statuses.add(notice[-1])
    answer = "H"
    if len(statuses) == 1:
        answer = "R" if row["flexible"] and "C" in statuses else "K"
    return answer, len(columns)*len(row["notices"])


def fit():
    dev = tasks(True)
    result = {}
    for name, keys in [("fixed", MENU), ("pairs", PAIRS),
                       ("five", KEYS[:5]), ("learned", KEYS)]:
        result[name] = select(dev, keys)
    chosen = result["learned"]["key"]
    result["removed"] = select(dev, [k for k in KEYS if k != chosen])
    return result


def select(dev, keys):
    scores = {}
    fields = 0
    for key in keys:
        answers = [apply(row, key) for row in dev]
        scores[key] = sum(a == row["gold"] for (a, _), row in zip(answers, dev))
        fields += sum(f for _, f in answers)
    return dict(key=max(scores, key=scores.get), scores=scores, fields=fields,
                joins=len(keys)*len(dev))


def show(row):
    def fmt(seq):
        return ",".join(map(str, seq))
    notices = " / ".join(fmt(n) for n in row["notices"])
    return "{} {} {} | {}".format("changed" if row["revised"] else "normal",
                                  "flex" if row["flexible"] else "restricted",
                                  fmt(row["booking"]), notices)


def prompt(row=None):
    rules = """This invented rail system uses one fixed nonempty subset of fields
1=train, 2=day, 3=platform to match a booking to each notice by equality.
Infer the subset from these examples. Each line is format, ticket, booking |
notices. A notice has those three fields plus C (canceled) or N (running).
Multiple notices are separated by /. For a changed format, no matching
notice, or conflicting matching statuses, answer H. Otherwise answer R if
canceled with a flex ticket, K in every other case including a restricted ticket.
"""
    examples = "".join(show(r)+" => "+r["gold"]+"\n" for r in tasks(True))
    if row is None:
        return rules+examples+"Return only the identifying field numbers in ascending order without separators."
    return rules+examples+show(row)+" =>\nReturn only the single answer letter R, K or H."


def digest(data):
    return hashlib.sha256(data).hexdigest()


def identity():
    return {f:digest((ROOT/f).read_bytes()) for f in ("acquisition.md", "acquisition.py")}


def lines(path):
    return list(map(json.loads, path.read_text().splitlines()))


def collect(dev):
    import os
    import time
    from importlib.metadata import version
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                      HF_HUB_DISABLE_TELEMETRY="1", TOKENIZERS_PARALLELISM="false")
    snapshot = (Path.home()/".cache/huggingface/hub/models--mlx-community--Qwen3-4B-Instruct-2507-4bit/snapshots"/REV)
    dest = ROOT/("fit.jsonl" if dev else "answers.jsonl")
    if dest.exists():
        raise FileExistsError(dest)
    if not dev:
        verify_fit()
    import mlx.core as mx
    import mlx_lm
    from mlx_lm.sample_utils import make_sampler
    mx.set_cache_limit(256*1024**2)
    t = time.perf_counter_ns
    start = t()
    model, tok = mlx_lm.load(str(snapshot))
    load_ns = t()-start
    meta = dict(revision=REV, source=identity(), load_ns=load_ns,
                python=sys.version.split()[0],
                packages={k:version(k) for k in ["mlx","mlx-lm","transformers","tokenizers"]})
    if dev:
        meta["fit"] = fit()
    else:
        meta["lock"] = digest((ROOT/"fit.jsonl").read_bytes())
    sampler = make_sampler(temp=0.0)
    with dest.open("x") as out:
        print(json.dumps(meta), file=out, flush=True)
        for r in ([None] if dev else tasks()):
            start = t()
            text = prompt(r)
            rendered = tok.apply_chat_template([{"role":"user","content":text}],
                tokenize=False, add_generation_prompt=True, enable_thinking=False)
            if len(tok.encode(rendered)) > 2048:
                raise ValueError("prompt too long")
            seq = list(mlx_lm.stream_generate(model,tok,rendered,max_tokens=12,sampler=sampler))
            mx.synchronize()
            ns = t()-start
            last = seq[-1]
            result = dict(i=None if dev else r["i"], prompt=digest(text.encode()),
                          rendered=digest(rendered.encode()), text="".join(z.text for z in seq),
                          inputs=last.prompt_tokens, outputs=last.generation_tokens, ns=ns)
            print(json.dumps(result), file=out, flush=True)


def validate(records, cases):
    meta, *predictions = records
    if meta["source"] != identity() or meta["revision"] != REV or len(predictions)!=len(cases):
        raise ValueError("source or coverage mismatch")
    for item, case in zip(predictions,cases):
        if (item["i"] != (case["i"] if case else None) or
            item["prompt"] != digest(prompt(case).encode()) or
            not (0 < item["inputs"] <= 2048 and 0 < item["outputs"] <= 12)):
            raise ValueError("wrong example, prompt or budget")
    return predictions


def verify_fit():
    data = lines(ROOT/"fit.jsonl")
    proposal = validate(data,[None])[0]["text"].strip()
    if data[0]["fit"] != fit():
        raise ValueError("development search changed")
    return proposal


def replay():
    proposal = verify_fit()
    cases = tasks()
    data = lines(ROOT/"answers.jsonl")
    if data[0]["lock"] != digest((ROOT/"fit.jsonl").read_bytes()):
        raise ValueError("broken fit lock")
    direct = validate(data,cases)
    fits = fit()
    strategies = {k:v["key"] for k,v in fits.items()}
    strategies.update(ordinary="12", proposal=proposal, unguarded=strategies["learned"])
    results = []
    work = {k:0 for k in strategies}
    for case, answer in zip(cases, direct):
        row = {"i":case["i"], "pattern":case["pattern"], "gold":case["gold"]}
        text = answer["text"].strip()
        row["direct"] = text if text in ("H","K","R") else "invalid"
        row["covered"] = any(apply(case,k)[0] == row["gold"] for k in MENU)
        for name,key in strategies.items():
            a, cost = apply(case,key,name!="unguarded") if key in KEYS else ("invalid",0)
            row[name] = a
            work[name] += cost
        results.append(row)
    def score(name):
        counts = [0]*8
        wins = losses = 0
        for r in results:
            ok = r[name] == r["gold"]
            counts[r["pattern"]-1] += ok
            learned = r["learned"] == r["gold"]
            wins += learned and not ok
            losses += ok and not learned
        return dict(total=sum(counts), patterns=counts, learned_wins=wins, learned_losses=losses,
                    ties=len(results)-wins-losses)
    summary = {k:score(k) for k in [*strategies,"direct"]}
    deltas = [a-b for a,b in zip(summary["learned"]["patterns"],summary["fixed"]["patterns"])]
    return dict(fit=fits, proposal=proposal, fields=work, summary=summary,
                omit_pattern=[sum(deltas)-x for x in deltas],
                uncovered=[r["i"] for r in results if not r["covered"]],
                recovered=[r["i"] for r in results if not r["covered"] and r["learned"]==r["gold"]],
                rows=results)


if __name__ == "__main__":
    if sys.argv[1:] in (["fit"],["test"]):
        collect(sys.argv[1]=="fit")
    elif len(sys.argv)==1:
        print(json.dumps(replay(),indent=2))
    else:
        raise SystemExit("Supply fit or test for offline generation, no arguments for recount")
