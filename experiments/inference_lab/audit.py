"""Independent readout. Python standard library only. Does not run a model."""
import argparse
from collections import Counter
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import re
from statistics import median

HERE = Path(__file__).resolve().parent
ORIGIN = HERE.parent / "training_journeys/results.json"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def cpu(data, verbose=True):
    plan = read(HERE/"cpu_protocol.json")
    require(data["program"]==sha(HERE/"itinerary.py") and
            data["protocol"]==sha(HERE/"cpu_protocol.json") and data["origin"]==sha(ORIGIN),
            "CPU inputs changed")
    prior = read(ORIGIN)["runs"]["13"]["sft"]["metrics"]["answers"]
    require(len(prior)==len(data["rows"])==27, "Missing journeys")
    names = ["full","cached","batch","batch_cached","draft","speculative","grid4","rule"]
    scores = {n:[0,0] for n in names}
    largest, shifted = 0, []
    changes = []
    accepted = proposed = calls = 0
    for i,moves in enumerate(product((5,6,7), repeat=3)):
        row = data["rows"][i]
        require(row["prompt"]==[3,8+i%7,*moves] and row["prior_sft"]==prior[i], "Prompt mismatch")
        place = i%7
        gold = []
        for move in moves:
            if move==5:
                place = (1,2,3,4,5,6,0)[place]
            elif move==7:
                place = (6,0,1,2,3,4,5)[place]
            gold.append(15+place)
        gold.append(1)
        out = row["outputs"]
        require(set(out)==set(names) and out["rule"]==gold,"Rule failure")
        for key,words in out.items():
            require(len(words)==4 and all(type(w) is int and 0<=w<22 for w in words),"Unknown ID")
            scores[key][0] += words==gold
            scores[key][1] += words[2]==gold[2]
        require(all(out[key]==out["full"] for key in names[1:4]+["speculative"]),"Greedy drift")
        if out["grid4"] != out["full"]:
            changes.append((i,out["full"]==gold,out["grid4"]==gold))
        errors = row["errors"]
        require(len(errors)==4 and errors[0]==[0,0] and
                all(len(pair)==2 and all(math.isfinite(x) and x>=0 for x in pair) for pair in errors),
                "Invalid logit differences")
        largest = max(largest,max(x[0] for x in errors))
        shifted.append(max(x[1] for x in errors))
        committed = []
        for cycle in row["cycles"]:
            guess, check = cycle["proposed"],cycle["target"]
            require(len(guess)==min(plan["draft_length"],4-len(committed))>0 and
                    len(check)==len(guess)+1 and all(type(x) is int and 0<=x<22 for x in guess+check),
                    "Invalid draft")
            calls += 1
            proposed += len(guess)
            keep = []
            for x,y in zip(guess,check):
                keep.append(y)
                if x!=y:
                    break
                accepted+=1
            else:
                keep.append(check[-1])
            keep = keep[:4-len(committed)]
            require(cycle["committed"]==keep, "Accepted past rejection")
            committed += keep
        require(committed==out["full"],"Cycle reconstruction failed")
    require(largest<=plan["atol"]<min(shifted),"Cache sensitivity failure")
    require(len(data["sweeps_ns"])==len(names),"Missing sweep")
    for i,sweep in enumerate(data["sweeps_ns"]):
        require(list(sweep)==names[i:]+names[:i] and all(type(v) is int and v>0 for v in sweep.values()),
                "Timing or order error")
    if verbose:
        print("27 journeys · exact itinerary, third ticket, median sweep ms")
        for name,(exact,last) in scores.items():
            times = [r[name]/1e6 for r in data["sweeps_ns"]]
            print(f"{name:14} {exact:2d} {last:2d} {median(times):9.4f} [{min(times):.4f}, {max(times):.4f}]")
        print("Largest cache error",largest,"smallest per-trip peak after shift",min(shifted))
        print("Accepted draft tokens",accepted,"of",proposed,"proposals in",calls,"cycles")
        print("Changed on rounding (index, before correct, after correct)", changes)
    return scores


def plan_order(plan):
    yield "profile", 0, 0, "fresh"
    for phase in ("development","confirmation"):
        for board in plan[phase]:
            for repeat in range(2):
                first = "reuse" if (repeat+board)%2 else "fresh"
                yield phase, board, repeat, first
                yield phase, board, repeat, "fresh" if first=="reuse" else "reuse"


def board(data, verbose=True):
    plan = read(HERE/"board_protocol.json")
    require(data["source"]=={k:sha(HERE/k) for k in ("board.py","serve.py","board_protocol.json")},
            "Serving inputs changed")
    require(data["inputs"]["model.safetensors"]==plan["weights_sha256"],"Weight identity")
    schedule = list(plan_order(plan))
    require(len(data["arms"])==len(schedule)==25,"Missing arms")
    groups = {}
    prompts, boards = {}, {}
    for arm, planned in zip(data["arms"],schedule):
        phase, station, repeat, policy = planned
        labels = ("phase","board","repeat","arm")
        require(tuple(arm[k] for k in labels)==planned and len(arm["rows"])==8,"Arm order")
        require(arm["peak_active_bytes"]>0,"Memory")
        seen = set()
        for i,r in enumerate(arm["rows"]):
            require(tuple(r[k] for k in labels)==planned and r["index"]==i,"Query order")
            prompt = r["prompt"]
            require(hashlib.sha256(prompt.encode()).hexdigest()==r["prompt_sha256"],"Prompt bytes")
            table = re.findall(r"^Service (\d{4}) \| gate ([A-H])$",prompt,re.M)
            require(len(table)==len(dict(table))==32 and
                    Counter(dict(table).values())==dict.fromkeys("ABCDEFGH",4),"Table")
            require(all(1000+400*station<=int(k)<1400+400*station for k,v in table),"Board overlap")
            require(boards.setdefault(station,table)==table,"Table changed")
            match = re.findall(r"^Requested service (\d{4})\. Gate letter\?",prompt,re.M)
            require(len(match)==1 and match[0] not in seen,"Query repeated")
            seen.add(match[0])
            target = dict(table)[match[0]]
            inputs = prompt, r["ids_sha256"], r["prompt_tokens"]
            require(prompts.setdefault((station,i),inputs)==inputs,"Arm inputs changed")
            require(0<=r["reused"]<r["prompt_tokens"] and
                    (r["reused"]>0)==(policy=="reuse" and i>0),"Reuse scope")
            require(1<=len(r["tokens"])<=plan["max_tokens"] and
                    not set(r["tokens"][:-1]).intersection(data["eos"]),"Stop boundary")
            stop = "end" if r["tokens"][-1] in data["eos"] else "cap"
            require(r["stop"]==stop and (stop=="end" or len(r["tokens"])==plan["max_tokens"]),"Stop")
            good = stop=="end" and r["answer"].strip()==target
            require(r["expected"]==target and r["correct"] is good,"Wrong answer score")
            clocks = [r[n+"_ns"] for n in ("prepare","prefill","decode","finish")]
            require(all(type(t) is int and t>=0 for t in clocks) and sum(clocks)==r["total_ns"]>0,"Timing")
            require(r["late"]==(r["total_ns"]>plan["deadline_ms"]*10**6),"Deadline")
        groups.setdefault((phase,policy),[]).extend(arm["rows"])
    for phase in ("development","confirmation"):
        ref, alt = (groups[phase,n] for n in ("fresh","reuse"))
        changes = sum(a["tokens"]!=b["tokens"] for a,b in zip(ref,alt))
        ratio = sum(x["total_ns"] for x in alt)/sum(x["total_ns"] for x in ref)
        if phase=="development":
            eligible = (not changes and ratio<.9 and
                        all(not x["late"] and x["stop"]=="end" for x in ref+alt))
            require(data["selected"]==("reuse" if eligible else "fresh"),"Selection drift")
        if verbose:
            print(phase,"token changes",changes,"time ratio",round(ratio,4))
    if verbose:
        print("Phase, arm, exact, attempts, late, seconds, median first / later ms, later prompt ms")
        for name,rows in groups.items():
            first = [r for r in rows if r["index"]==0]
            later = [r for r in rows if r["index"]>0]
            print(*name,sum(r["correct"] for r in rows),len(rows),sum(r["late"] for r in rows),
                  round(sum(r["total_ns"] for r in rows)/1e9,3),
                  *(round(median(r[k+"_ns"] for r in cases)/1e6,2) for cases,k in
                    ((first,"total"),(later,"total"),(later,"prefill"))))
        print("Frozen choice",data["selected"])
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", type=Path, default=HERE/"cpu_run.json")
    parser.add_argument("--board", type=Path, default=HERE/"board_run.json")
    parser.add_argument("--only", choices=["cpu","board"])
    args = parser.parse_args()
    if args.only!="board":
        cpu(read(args.cpu))
    if args.only!="cpu":
        board(read(args.board))


if __name__=="__main__":
    main()
