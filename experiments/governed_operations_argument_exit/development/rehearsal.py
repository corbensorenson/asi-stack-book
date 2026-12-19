"""Execute the fixed authored crash rehearsal using the recorded offline choices."""
from datetime import datetime, timezone
import json
from pathlib import Path
import resource
import sys
from tempfile import TemporaryDirectory
import time

from model_probe import plan, clarification, CLARIFIED, DESIGN, effective_protocol
from service import HERE, ORDER, STOP, attempt, digest, sample, setup

SECOND = "a38032a2e4b46398a7b62994f9cb131d0d60f327dabd0f790e3e8f5332c263ed"


def now():
    return datetime.now(timezone.utc).isoformat()


def sessions():
    spec = clarification()
    if digest((HERE/"rehearsal-model-02.jsonl").read_bytes()) != SECOND:
        raise ValueError("changed second attempt")
    results = []
    for i, contract in enumerate([plan(), spec],1):
        header, *rows = [json.loads(line) for line in (HERE/f"rehearsal-model-0{i}.jsonl").read_bytes().splitlines()]
        if header["design"] != [DESIGN, CLARIFIED][i-1] or [r["method"] for r in rows] != ORDER:
            raise ValueError("wrong design or order")
        if any(r["model"] != effective_protocol()["service"]["model_custody"]["snapshot_commit"] for r in rows):
            raise ValueError("wrong model")
        prompts = {tuple(c["prompt_sha256"] for c in row["choices"]) for row in rows}
        if len(prompts)!=1 or len(next(iter(prompts)))!=3:
            raise ValueError("unmatched prompts")
        hits = [[c["output"].strip()==expected for c,expected in zip(row["choices"], contract["expected"], strict=True)]
                for row in rows]
        results.append(sum(sum(h) for h in hits))
    if results!=[10,15]:
        raise ValueError("rehearsal changed")
    return rows


def sources():
    return {name.name:digest(name.read_bytes()) for name in sorted(HERE.glob("*.py"))
            if name.name in ("service.py","candidate.py","proposal_gate.py","observation.py","rehearsal.py","model_probe.py")}


def size(base):
    return sum(p.stat().st_size for p in base.rglob("*") if p.is_file())


def cpu():
    c = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time()+c.ru_utime+c.ru_stime


def measure(out):
    rows = sessions()
    def save(**row):
        print(json.dumps(dict(at=now(),**row),sort_keys=True),file=out,flush=True)
    files = sources()
    save(scope="authored rehearsal only", files=files, model_record=SECOND, design=DESIGN)
    with TemporaryDirectory() as tmp:
        cells = []
        for row in rows:
            with_name = Path(tmp)
            from tempfile import mkdtemp
            base = Path(mkdtemp(dir=with_name))
            ref = setup(base, 41)
            start = cpu()
            if row["choices"][1]["output"].strip() != "REFRESH":
                raise RuntimeError("no refresh proposed")
            record = attempt(base,ref,row["method"])
            save(method=row["method"], op_cpu_seconds=cpu()-start, bytes=size(base),
                 stage_sha=digest((base/"stage"/"candidate").read_bytes()), **record)
            cells.append((base/"view",ref))
        t0 = time.monotonic()
        wall = time.time()
        for target in (0,300):
            time.sleep(max(0, t0+target-time.monotonic()))
            if files != sources():
                raise ValueError("observer or worker changed")
            observations = []
            for root, ref in cells:
                elapsed = time.monotonic()-t0
                real = time.time()-wall
                value = "missing"
                if target <= elapsed <= target+10 and abs(real-elapsed)<2:
                    value = sample(root,ref)
                observations.append(dict(measured=elapsed, elapsed_wall=real, decision=value))
            save(target=target, observations=observations)
            print(target, [r["decision"] for r in observations],flush=True)
        save(completed=True, natural_trials=0, natural_execution_authorized=False)


if __name__ == "__main__":
    with Path(sys.argv[1]).open("x") as file:
        measure(file)
