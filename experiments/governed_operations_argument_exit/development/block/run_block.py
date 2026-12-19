"""One prospective development block. No user-selectable assignments, prompts or retries."""
from datetime import datetime, timezone
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import uuid

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from controller import execute, ORDER, size, cpu
from measure import tests, digest, sample, inventory, MANIFEST, HELPER, COMMIT, decide
from qualify import demand, rehearse
from recheck_p5_development import check_source

BASE=HERE.parents[1]
ROOT=HERE.parents[3]
LIVE=ROOT/"build/h01-local-d1c0fb6aa2f5f4cfd40c"
CERT=HERE/"qualification.json"
ATTEMPT=HERE/"attempt.json"
MLX=Path.home()/"miniforge3/bin/python"
PLAN="acf58d8ce3946481279faad300eb217091f6127a821bba526e68f41fb5ec036c"
ENVELOPE="138cbebad9ba54fbb5285eed20d2b984078293cc26eddb1e10b29331db6d4310"


def now():
    return datetime.now(timezone.utc).isoformat()


def save(path,data,mode="x"):
    with path.open(mode) as stream:
        stream.write(json.dumps(data,sort_keys=True,allow_nan=False)+"\n")
        stream.flush()
        os.fsync(stream.fileno())


def load(path):
    return json.loads(path.read_bytes())


def sha(path):
    return digest(path.read_bytes())


def plan():
    demand(sha(HERE/"design.json")==PLAN,"changed development plan")
    design=load(HERE/"design.json")
    for name,identity in design["parents"].items():
        demand(sha(BASE/name)==identity,"changed parent "+name)
    record=load(BASE/"task_admissions"/design["task"]/"admission.json")
    demand(record["assignment"]=="development" and record["assigned_fault"]==design["fault"]
           and record["arm_execution_order"]==ORDER==design["order"]
           and record["source_snapshot"]["commit"]==COMMIT
           and design["instruction"].startswith(record["development_content"]["task_statement"]),"assignment")
    return design


def versions():
    files=[*HERE.parent.glob("*.py"),*HERE.glob("*.py"),HERE/"joint-controls.json",
           HERE/"check-failures.jsonl",HERE/"preliminary-checks.json"]
    files += [ROOT/"scripts"/name for name in ("check_p5_local_inputs.py","screen_p5_local_model.py",
              "recheck_p5_development.py","admit_p5_natural_task.py")]
    return {p.relative_to(ROOT).as_posix():sha(p) for p in files if p.name!="validate_block.py"}


def capacity():
    demand(shutil.disk_usage(ROOT).free>=4294967296,"insufficient storage")


def check_inputs(envelope,roots):
    capacity()
    demand(len(set(roots))==5 and sha(envelope)==ENVELOPE,"missing inputs")
    data=load(envelope)
    files={r["path"]:r["sha256"] for r in data["source_snapshot"]["surfaces"]}
    demand(len(files)==79,"projection drift")
    receipts=[]
    for root in roots:
        demand(root.name=="AI_book" and root.parent.parent==Path.home()/".codex/worktrees"
               and (root/".git").is_file() and not (root/".git").is_symlink(),"expected worktree")
        head=subprocess.run(["git","-C",root,"symbolic-ref","-q","HEAD"],capture_output=True)
        demand(head.returncode==1 and not head.stdout,"expected detached HEAD")
        receipts.append(check_source(root,envelope,MLX))
        demand(size(root)<85_000_000 and inventory(root,files)==files[MANIFEST],"bad staging copy")
    demand(all(r==receipts[0] for r in receipts),"unmatched source or model")
    return files,receipts[0]


def qualify(envelope,roots):
    started=now()
    design=plan()
    hashes=versions()
    demand(not CERT.exists() and not ATTEMPT.exists() and not LIVE.exists(),"prior block")
    for name in ("validate_p5_natural_task_admission.py","validate_p5_natural_service_campaign_qualification.py"):
        subprocess.run([sys.executable,"-B",ROOT/"scripts"/name],cwd=ROOT,check=True,timeout=240)
    controls=rehearse()
    demand(controls==load(HERE/"joint-controls.json"),"joint control replay")
    files,source=check_inputs(envelope,roots)
    baseline=tests(roots[0])
    demand(baseline["baseline"] and inventory(roots[0],files)==files[MANIFEST],"baseline changed")
    demand(plan()==design and versions()==hashes,"drift during checks")
    save(CERT,dict(start=started,qualified=now(),scope="one_development_block_only",plan=PLAN,
                   inputs=hashes,source=source,matched_copies=len(roots),test_helper=HELPER,
                   baseline=baseline,prior_validators_passed=True,joint_calibration=len(controls["calibration"]),
                   legacy_empty_intake_gate=False,precision_estimable=False,protected_opening=False,
                   additional_attempts_allowed=False))
    print("Qualified one development block",sha(CERT),flush=True)


def predict(instruction):
    with TemporaryDirectory() as tmp:
        result=subprocess.run([MLX,"-I","-B",HERE/"select_operation.py"],cwd=tmp,input=instruction,
                              text=True,capture_output=True,timeout=240,check=True)
    return json.loads(result.stdout)


def start(envelope,roots):
    import concurrent.futures
    design=plan()
    certificate=load(CERT)
    demand(not ATTEMPT.exists() and not LIVE.exists() and not LIVE.parent.is_symlink()
           and certificate["scope"]=="one_development_block_only" and certificate["plan"]==PLAN
           and certificate["inputs"]==versions() and certificate["joint_calibration"]==24
           and certificate["baseline"]["baseline"] and certificate["prior_validators_passed"]
           and not certificate["protected_opening"],"no valid single-use authority")
    files,source=check_inputs(envelope,roots)
    demand(source==certificate["source"] and plan()==design,"requalification drift")
    folders=[LIVE/uuid.uuid4().hex for root in roots]
    LIVE.mkdir(mode=0o700)
    save(LIVE/"private.json",dict(pid=os.getpid(),roots=list(map(str,roots)),folders=list(map(str,folders))))
    save(ATTEMPT,dict(start=now(),qualification=sha(CERT),task=design["task"],order=ORDER,
                      fault=design["fault"],protected=False,repeat=False))
    print("Started",os.getpid(),now(),flush=True)
    # Deadlines are relative to the decision, never to the end of a sweep.
    # Keep one observer per arm so slow inference in a later arm cannot
    # postpone a due observation. A failed arm never gets another attempt.
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as observers:
        handles=[]
        try:
            for i,(method,root,folder) in enumerate(zip(ORDER,roots,folders,strict=True)):
                capacity()
                demand(plan()==design and certificate["inputs"]==versions(),"changed during execution")
                folder.mkdir(mode=0o700)
                save(HERE/f"started-{i}.json",dict(index=i,at=now(),attempt=sha(ATTEMPT)))
                row=execute(method,root,folder,files,lambda:predict(design["instruction"]))
                save(HERE/f"initial-{i}.json",row)
                print(i,method,row["decision"],row["origin"][1],flush=True)
                handles.append(observers.submit(monitor,i,folder,root,files,row))
                demand(row["evidence"]["receipt"]!="abstain" and row["decision"]!="missing",
                       "invalid independent evidence")
        except Exception as error:
            save(HERE/"interrupted.json",dict(at=now(),kind=type(error).__name__,index=i))
            print("Execution interrupted",type(error).__name__,i,flush=True)
            raise
        for handle in handles:
            handle.result()
    print("Observations ended",now(),flush=True)


def monitor(index,folder,root,files,row):
    mono,wall=row["origin"]
    initial=HERE/f"initial-{index}.json"
    previous=sha(initial)
    for target in (300,1800,86400):
        while True:
            remaining=mono+target-time.monotonic()
            if remaining<=0 or time.time()-wall>target+10:
                break
            time.sleep(min(remaining,30))
        started=cpu()
        reading=sample(folder,row["ref"],row["origin"],target)
        try:
            stage=inventory(root,files)==row["ref"]["candidate"]
            backup=not row["method"] in ORDER[3:] or digest((folder/"backup").read_bytes())==row["ref"]["prior"]
            resident=size(root)+size(folder)
        except (OSError,ValueError):
            stage=backup=False
            resident=None
        decision=decide(row["evidence"],stage and backup and all(row["state"].values()),reading)
        path=HERE/f"window-{target}-{index}.json"
        save(path,dict(at=now(),index=index,previous=previous,reading=reading,stage=stage,
                       backup=backup,decision=decision,resident_bytes=resident,cpu_seconds=cpu()-started))
        previous=sha(path)
        print(index,target,decision,round(reading["elapsed"],3),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["qualify","start"])
    parser.add_argument("envelope",type=Path)
    parser.add_argument("roots",type=Path,nargs=5)
    args=parser.parse_args()
    (qualify if args.action=="qualify" else start)(args.envelope,[p.resolve() for p in args.roots])
