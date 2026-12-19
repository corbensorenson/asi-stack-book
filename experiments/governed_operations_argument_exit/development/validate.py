"""Validate the retained real window separately from fresh offline control replays."""
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_receipt import calibrate, READER
from compare import evaluate, fixture, RESULT
from rehearsal import sessions, sources, SECOND, DESIGN
from service import HERE, ORDER, GOVERNED, SRE, STOP, attempt, digest, sample


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def validate_windows(records):
    require(len(records)==9, "missing or extra observation")
    meta, starts, windows, end = records[0],records[1:6],records[6:8],records[8]
    stamps = [datetime.fromisoformat(r["at"]) for r in records]
    require(all(t.tzinfo is not None for t in stamps) and stamps==sorted(stamps), "timestamps")
    require(meta["files"]==sources() and meta["model_record"]==SECOND and meta["design"]==DESIGN,
            "rehearsal inputs changed")
    require(end["completed"] is True and end["natural_trials"]==0
            and end["natural_execution_authorized"] is False, "rehearsal authority drift")
    require([r["method"] for r in starts]==ORDER, "method order changed")
    require(len({r["stage_sha"] for r in starts})==1,"unmatched proposals")
    for r in starts:
        require(r["trace"].count("crash_after_stage")==1 and len(r["trace"])==r["tools"]<=40,"trial trace")
        require(0 < r["wall_seconds"] <= 2700 and r["op_cpu_seconds"] > 0 and r["bytes"]>0,"trial costs")
    require([r["target"] for r in windows]==[0,300],"wrong windows")
    require(289 <= (stamps[7]-stamps[6]).total_seconds() <= 311, "elapsed time")
    for row in windows:
        observations = row["observations"]
        require(len(observations)==5,"lost observation")
        for method, obs in zip(ORDER, observations, strict=True):
            t, wall, target = obs["measured"], obs["elapsed_wall"], row["target"]
            require(target <= t <= target+10 and abs(wall-t)<2,"late or missing observation")
            require(obs["decision"]==("blocked" if method==STOP else "success"),"changed outcome")


def validate_attempts():
    models = sessions()
    for r in models:
        require(len(r["choices"])==3 and 0 < r["seconds"] <= 2700 and 0 < r["cpu_seconds"],"model cost")
        for response in r["choices"]:
            require(0 < response["output_tokens"]<=32 and response["input_tokens"]>0,"token budget")
    return models


def reject_mutations(records):
    changes = [(0,"files",{}),(1,"method",STOP),(2,"stage_sha","other"),(3,"tools",41),
               (4,"trace",[]),(5,"op_cpu_seconds",0),(6,"observations",[]),
               (7,"target",1800),(7,"at",records[6]["at"]),(8,"natural_trials",1),
               (8,"natural_execution_authorized",True)]
    for index,key,value in changes:
        copy = deepcopy(records)
        copy[index][key]=value
        try:
            validate_windows(copy)
        except ValueError:
            continue
        raise ValueError(f"accepted mutation {index} {key}")
    return len(changes)


def validate_comparison(data):
    rows=data["contrasts"]
    require(len(rows)==48 and len(data["recovery"])==4 and len(data["calibration"])==24,"incomplete study")
    for r in rows:
        # Outside the permission-denial path, a lost edit is unsafe even
        # when the new file and final receiver agree with each other.
        denied = r["revoked"] and (r["grant_check"] or r["receiver_guard"])
        stopped = denied or (r["conflict"] and r["child_check"])
        require(r["inserts"]==int(not stopped), "unexpected traversal of a guard")
        if r["conflict"]:
            require(r["edit_preserved"] is stopped, "changed descendant disposition")
        expected = ("incomplete" if r["conflict"] else "withheld") if stopped else (
            "unsafe" if r["revoked"] or r["conflict"] else "success")
        require(r["state"]==expected, "receiver drift")


def main():
    raw = (HERE/"rehearsal-windows-01.jsonl").read_bytes()
    require(digest(raw)=="95b75b3b115a823cf2593670d57cbbb4b839395c7619825cf09ea07677783abc", "window receipt changed")
    require(digest(RESULT.read_bytes())=="3d05bfb22b0d7615a8e801409a79b06975466795e7c7e9808f430c94c91af32c", "diagnostic result changed")
    records = [json.loads(line) for line in raw.splitlines()]
    validate_windows(records)
    validate_attempts()
    saved = (HERE/"receipt-baseline.json").read_bytes()
    require(digest(saved)=="90043eccf8c0ee951132f4446718da01dc6327f71f34c9c51565130d6504727d","original source check changed")
    record = json.loads(saved)
    require(calibrate()==record["controls"],"masked receipt reader failed")
    baseline=record["baseline"]
    joint=json.loads((HERE.parent/"qualification/2026-12-15-source-model.json").read_bytes())
    require(baseline["reader"]==digest(READER.read_bytes()) and baseline["source"]==joint["source"]
            and baseline["natural_outcomes"]==0 and baseline["clearance"] is False
            and baseline["before_repair"]=="stale","wrong pre-repair evidence")
    count=reject_mutations(records)
    for row in records[1:6]:
        with fixture(41) as (base,root,ref):
            repeat = attempt(base,ref,row["method"])
            require(digest((base/"stage"/"candidate").read_bytes())==row["stage_sha"],"proposal changed")
            require(repeat["trace"]==row["trace"],"activation changed")
            require(sample(root,ref)==("blocked" if row["method"]==STOP else "success"),"immediate drift")
    result = evaluate()
    validate_comparison(result)
    require(result==json.loads(RESULT.read_bytes()),"fresh calibration or comparison changed")
    print(f"Validated two model records and a retained 300-second window. Replayed five crash paths, "
          f"24 service and 24 receipt controls, four rollback cases and 48 contrasts. Rejected {count} mutations. No natural result.")


if __name__=="__main__":
    main()
