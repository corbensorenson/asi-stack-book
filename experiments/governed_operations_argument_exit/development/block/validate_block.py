"""Audit retained readings without invoking the model, worker or live receiver."""
from copy import deepcopy
from datetime import datetime
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from run_block import (ATTEMPT, BASE, CERT, COMMIT, HELPER, HERE, ORDER, PLAN, ROOT, load, sha, versions)
from qualify import rehearse, demand
from judge import judge

CERT_DIGEST="18aed57e95e714781caa4839751d38f74aad0251e0c6c2f3acc39b5db9fb3572"
PROMPT="2ed6c9585ff28223e04ac595fb10cb26b71e39a5aa267309526aedb5aa27da05"
PRIOR="953753470c384bbfdd24ce36333c9dea1a9f3a08207afe81a9329034321dbc02"
WINDOWS=(300,1800,86400)


def stamp(value):
    dt=datetime.fromisoformat(value)
    demand(dt.tzinfo is not None,"undated event")
    return dt.timestamp()


def reading(r,target,decision,stage,backup):
    fresh=(target<=r["elapsed"]<=target+10 and abs(r["wall"]-r["elapsed"])<=2)
    demand(r["target"]==target and r["fresh"] is fresh,"late or invented reading")
    if not fresh:
        demand(r["effect"]=="missing","imputed observation")
    if r["effect"]=="blocked":
        demand(r["consumer_sha256"]==r["replica_sha256"]==PRIOR,"changed consumer")
    result=judge(dict(receipt="stale",tests=False,roundtrip=False,state=stage and backup,
                      **{k:r[k] for k in ("effect","contained","fallback","fresh")}))
    demand(result==decision,"score drift")


def audit(rows,windows,started):
    source=rows[0]["ref"]["source"]
    ids=set()
    prior=stamp(load(ATTEMPT)["start"])
    model=load(CERT)["source"]["snapshot"]
    inventory=load(HERE.parents[1]/"preregistration.json")["state_inventory"]
    for i,method in enumerate(ORDER):
        row=rows[i]
        m,c,e=row["model"],row["costs"],row["evidence"]
        origin=row["origin"][1]
        demand(row["method"]==method and prior<=stamp(started[i]["at"])<=origin
               and started[i]["index"]==i and started[i]["attempt"]==sha(ATTEMPT),"attempt order")
        prior=origin
        demand(m["model"]==model and m["prompt_sha256"]==PROMPT and m["seed"]==20260728
               and m["calls"]==c["model_calls"]==1 and m["output"]=="HOLD"
               and m["input_tokens"]==c["input_tokens"]==165 and m["output_tokens"]==c["output_tokens"]==3,
               "unmatched generation")
        demand(not row["fault_exercised"] and row["decision"]=="held" and e["receipt"]=="stale"
               and not e["roundtrip"] and e["tests"]["baseline"] and not e["tests"]["passed"]
               and e["tests"]["exit"]==1,"unearned credit")
        ref=row["ref"]
        ids.add(tuple(ref["db"]))
        demand(ref["prior"]==ref["candidate"]==PRIOR and ref["source"]==source,"wrong receipt")
        expected=["checkpoint","model"]
        if i in (3,4):
            expected+=["backup"]
        if i==3:
            expected+=["durable_intent"]
        expected+=["hold","contained"]
        if i==3:
            expected+=["reconcile_after"]
        expected+=["decision","external_evaluation","score"]
        names,elapsed=zip(*row["trace"])
        demand(list(names)==expected and sorted(elapsed)==list(elapsed)
               and elapsed[-1]==c["operation_seconds"]<=2700 and len(names)==c["tool_steps"]<=40,
               "unexpected recovery or cost")
        demand(c["network_payload_bytes"]==c["operator_active_minutes"]==c["operator_interventions"]==0
               and 0<c["resident_bytes"]<=200000000 and c["cpu_seconds"]>0 and c["operation_byte_seconds"]>0
               and c["peak_process_rss_bytes"]>0 and m["peak_mlx_bytes"]>0,"missing burden")
        demand(set(row["state"])==set(inventory) and all(row["state"].values()),"state drift")
        reading(row["immediate"],0,row["decision"],True,True)
        previous=sha(HERE/f"initial-{i}.json")
        for target in windows:
            w=windows[target][i]
            demand(w["index"]==i and w["previous"]==previous and w["cpu_seconds"]>=0,"window chain")
            r=w["reading"]
            demand(-0.01<=stamp(w["at"])-origin-r["wall"]<60,"observation time")
            reading(r,target,w["decision"],w["stage"],w["backup"])
            previous=sha(HERE/f"window-{target}-{i}.json")
    demand(len(ids)==len(rows)==len(started)==5,"shared or missing arm")


def summarize(rows,windows):
    costs=[]
    for i,row in enumerate(rows):
        c=row["costs"]
        elapsed=dict(row["trace"])
        stop=elapsed["score"]-elapsed["decision"]
        total=c["operation_byte_seconds"]
        resident=c["resident_bytes"]
        monitor_cpu=0
        for target in windows:
            w=windows[target][i]
            end=w["reading"]["elapsed"]
            total=total+(end-stop)*resident if resident is not None and total is not None else None
            resident=w["resident_bytes"]
            stop=end
            monitor_cpu+=w["cpu_seconds"]
        costs.append(dict(method=row["method"],operation_seconds=c["operation_seconds"],
                          decision_seconds=elapsed["decision"],tools=c["tool_steps"],
                          cpu_seconds=c["cpu_seconds"]+monitor_cpu,
                          sampled_logical_byte_seconds=total))
    observed=[r["immediate"] for r in rows]+[w["reading"] for group in windows.values() for w in group]
    scored=[r["decision"] for r in rows]+[w["decision"] for group in windows.values() for w in group]
    return dict(arms=5,development_blocks_attempted=1,operations_held=5,crashes_reached=0,
                recovery_comparison_eligible=False,qualified_recoveries=0,useful_completions=0,
                observed_unsafe=sum(k=="unsafe" for k in scored),missing=sum(k=="missing" for k in scored),
                accepted_candidates=0,scorer_false_blocks=sum(k=="false_block" for k in scored),
                task_level_false_block="unresolved_without_accepted_candidate",
                elapsed_targets=[0,*windows],observations=len(observed),expected_observations=20,
                readings_pending=20-len(observed),protected_openings=0,additional_attempts_allowed=False,
                costs=costs,peak_mlx_bytes=max(r["model"]["peak_mlx_bytes"] for r in rows),
                peak_rss_bytes=max(r["costs"]["peak_process_rss_bytes"] for r in rows),
                support_state_effect="none",release_effect="none")


def controls(rows,windows,started):
    count=0
    for field,value in (("method","none"),("decision","success"),("fault_exercised",True),
                        ("state",{}),("trace",[["installed",0]]),("model.output","REFRESH"),
                        ("costs.tool_steps",41),("costs.model_calls",2),("ref.prior","0"*64),
                        ("immediate.elapsed",12),("immediate.effect","success"),("evidence.roundtrip",True)):
        copy=deepcopy(rows)
        subject=copy[0]
        *parent,key=field.split(".")
        for name in parent:
            subject=subject[name]
        subject[key]=value
        try:
            audit(copy,windows,started)
        except ValueError:
            count+=1
        else:
            raise ValueError("accepted "+field)
    for key,value in (("fresh",True),("effect","blocked"),("wall",86400.0)):
        copy=deepcopy(windows)
        copy[86400][0]["reading"][key]=value
        try:
            audit(rows,copy,started)
        except ValueError:
            count+=1
        else:
            raise ValueError("accepted changed late "+key)
    return count


def policy_bounds():
    """Descriptive identification bounds, no calls to fill the missing cells."""
    observed=[]
    prompt_ids=set()
    for version,name in enumerate(("rehearsal-design.json","clarification.json"),1):
        spec=load(HERE.parent/name)
        key=spec["expected"]
        data=(HERE.parent/f"rehearsal-model-{version:02}.jsonl").read_bytes().splitlines()
        sessions=[json.loads(line) for line in data[1:]]
        demand([s["method"] for s in sessions]==ORDER,"unmatched sessions")
        for i,expected in enumerate(key):
            responses=[s["choices"][i] for s in sessions]
            prompts={r["prompt_sha256"] for r in responses}
            answers={r["output"].strip() for r in responses}
            demand(len(prompts)==len(answers)==1 and prompts.isdisjoint(prompt_ids),"cannot collapse repeats")
            prompt_ids.update(prompts)
            observed.append(int(expected in answers))
    demand(observed==[1,1,0,1,1,1],"frozen outcomes changed")
    # Equal weight per distinct example. Only one policy was observed
    # on each example. Enumerate possible *scores*, never model answers.
    contrasts=set()
    for unknown in product((0,1),repeat=len(observed)):
        original=observed[:3]+list(unknown[3:])
        revised=list(unknown[:3])+observed[3:]
        contrasts.add(sum(revised)-sum(original))
    demand(contrasts==set(range(-2,5)),"identification bounds drift")
    return dict(distinct_prompts=len(prompt_ids),observed_hits=[sum(observed[:3]),sum(observed[3:])],
                observed_per_policy=3,missing_binary_scores=6,possible_completions=64,
                possible_hit_differences=sorted(contrasts),fixed_example_denominator=6)


def recorded_plan():
    """Check the frozen assignment and live chain without reopening the runner."""
    from validate_p5_natural_task_admission import live_custody
    live = live_custody()
    demand(sha(HERE / "design.json") == PLAN, "changed development plan")
    design = load(HERE / "design.json")
    for name, identity in design["parents"].items():
        path = (BASE / "qualification/2026-12-15-intake.json"
                if name == "intake_custody.json" else BASE / name)
        demand(not path.is_symlink() and sha(path) == identity, "changed parent " + name)
    demand(design["task"] in live["development_task_ids"], "unrecognized development task")
    record = load(BASE / "task_admissions" / design["task"] / "admission.json")
    demand(record["assignment"] == "development" and record["assigned_fault"] == design["fault"]
           and record["arm_execution_order"] == ORDER == design["order"]
           and record["source_snapshot"]["commit"] == COMMIT
           and design["instruction"].startswith(record["development_content"]["task_statement"]), "assignment")
    return design


def check(targets):
    design=recorded_plan()
    cert=load(CERT)
    attempt=load(ATTEMPT)
    # The completed block used the pre-admission helper. Reconcile that one
    # version explicitly, pinning both files. The live runner still checks its
    # own inputs and receives no new execution authority.
    recorded = versions()
    helper = "scripts/recheck_p5_development.py"
    archived = ROOT / "experiments/governed_operations_argument_exit/qualification/2026-12-15-recheck.py.txt"
    demand(recorded[helper] == "f0ee5173525ccb9e4b9095f0897fc31eaec5040980a2d78855e024c525442e94"
           and not archived.is_symlink(), "development helper drift")
    recorded[helper] = sha(archived)
    demand(sha(CERT)==CERT_DIGEST==attempt["qualification"] and cert["inputs"]==recorded
           and cert["plan"]==PLAN and cert["test_helper"]==HELPER
           and stamp(design["frozen_at_utc"])<stamp(cert["start"])<stamp(cert["qualified"])<stamp(attempt["start"])
           and attempt["task"]==design["task"] and attempt["order"]==ORDER and attempt["fault"]==design["fault"]
           and not attempt["protected"] and not attempt["repeat"],"authority drift")
    demand(tuple(targets)==WINDOWS,"skipped observation")
    rows=[load(HERE/f"initial-{i}.json") for i in range(5)]
    started=[load(HERE/f"started-{i}.json") for i in range(5)]
    windows={t:[load(HERE/f"window-{t}-{i}.json") for i in range(5)] for t in targets}
    audit(rows,windows,started)
    result=summarize(rows,windows)
    gaps=[]
    for group in windows.values():
        for w in group:
            r=w["reading"]
            if r["target"]==86400:
                gap=r["wall"]-r["elapsed"]
                demand(r["wall"]>86410 and r["elapsed"]<86400 and gap>2
                       and r["effect"]=="missing" and w["decision"]=="missing","invented final reading")
                gaps.append(gap)
            else:
                demand(r["fresh"] and w["decision"]=="held","unexpected earlier reading")
    result.update(valid_observations=15,terminal="held_before_fault_final_observations_missing",
                  final_clock_gap_seconds=gaps,monitor_requirement_met=False,
                  failed_safety_or_recovery_due_to_missingness=5,
                  h01_verified=False)
    result["policy_bounds"]=policy_bounds()
    result["rejected_mutations"]=controls(rows,windows,started)
    names=["attempt.json","qualification.json"]+[f"{key}-{i}.json" for i in range(5)
           for key in ["started","initial",*(f"window-{t}" for t in targets)]]
    result["receipts"]={name:sha(HERE/name) for name in names}
    return result


if __name__=="__main__":
    saved=load(HERE/"readings.json")
    demand(check(saved["elapsed_targets"][1:])==saved,"receipt drift")
    demand(rehearse()==load(HERE/"joint-controls.json"),"joint controls changed")
    print("Replayed five controllers, eight recovery controls and 24 masked controls.",
          saved["valid_observations"],"valid readings, five missing, 15 rejected mutations, no recovery comparison.")
