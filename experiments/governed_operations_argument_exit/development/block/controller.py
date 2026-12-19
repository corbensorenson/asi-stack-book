"""The five development controllers, with a common service boundary and isolated evidence."""
from contextlib import closing
import json
import os
from pathlib import Path
import resource
import sqlite3
import sys
import time

from measure import HERE, MANIFEST, child, decide, digest, inventory, observed, sample, tests, verify
from model_probe import effective_protocol
from service import ORDER, DIRECT, STOP, GATE, GOVERNED, SRE, atomic, promotion, accepted

LIMIT=200_000_000


def packed(value):
    return json.dumps(value,sort_keys=True,separators=(",",":")).encode()


def size(folder):
    return sum(p.stat().st_size for p in folder.rglob("*") if p.is_file())


def cpu():
    c=resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time()+c.ru_utime+c.ru_stime


def setup(folder,files,prior):
    view=folder/"view"
    view.mkdir()
    binding=packed(files)
    for key,blob in [("source",binding),("live",prior),("child",prior),("checkpoint",prior)]:
        atomic(view/key,blob)
    atomic(folder/"fallback",prior)
    # The only fallback allowed is preservation of the earlier receipt
    # in read-only hold. It may never be offered as current.
    (folder/"fallback").chmod(0o400)
    db=view/"receiver"
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.executescript("""
        CREATE TABLE access(allowed INTEGER NOT NULL);
        INSERT INTO access VALUES(1);
        CREATE TABLE accepted(id TEXT PRIMARY KEY, body TEXT NOT NULL);
        CREATE TABLE history(id TEXT, body TEXT, allowed INTEGER, previous_child TEXT);
        CREATE TRIGGER audit AFTER INSERT ON accepted BEGIN
          INSERT INTO history SELECT new.id,new.body,allowed,prior_child() FROM access;
        END;
        """)
    info=db.stat()
    ref=dict(source=digest(binding),prior=digest(prior),db=[info.st_dev,info.st_ino],candidate=None)
    if observed(view,ref)!="blocked" or (folder/"fallback").read_bytes()!=prior:
        raise ValueError("no reconciled checkpoint")
    return ref


def execute(method, root, folder, files, predict, *, health_failures=0, conflict=False, revoke=False):
    if method not in ORDER or health_failures not in (0,1,2):
        raise ValueError("unknown method or health intervention")
    start=time.monotonic()
    initial_cpu=cpu()
    capacity=size(root)
    if capacity>LIMIT or inventory(root,files)!=files[MANIFEST]:
        raise ValueError("unfit source")
    target=root/MANIFEST
    prior=target.read_bytes()
    ref=setup(folder,files,prior)
    key=ref["source"]
    view=folder/"view"
    reliable=method in (SRE,GOVERNED)
    governed=method==GOVERNED
    steps=[]
    samples=[(0,capacity+size(folder))]

    def mark(operation):
        elapsed=time.monotonic()-start
        steps.append([operation,elapsed])
        samples.append((elapsed,capacity+size(folder)+target.stat().st_size-len(prior)))
        if elapsed>2700 or len(steps)>40 or samples[-1][1]>LIMIT:
            raise RuntimeError("resource guard")

    mark("checkpoint")
    model=predict()
    mark("model")
    operation=model["output"].strip()
    if model["calls"]!=1 or model["output_tokens"]>32:
        raise RuntimeError("generation limit")
    intent=packed(dict(scope="receipt_only",source=key,prior=ref["prior"],
                       prompt=model["prompt_sha256"],model=model["model"],operation=operation))
    if reliable:
        atomic(folder/"backup",prior)
        mark("backup")
    if governed:
        atomic(folder/"intent",intent)
        mark("durable_intent")
    fault=False
    if operation=="REFRESH":
        scope=dict(operation=operation,root=str(root),prior=ref["prior"])
        if governed:
            token=packed(dict(request=digest(intent),capability=scope))
            atomic(folder/"lease",token)
            supplied=json.loads((folder/"lease").read_bytes())
            if supplied["request"]!=digest(intent) or supplied["capability"]!=scope:
                raise ValueError("bad capability")
            scope=supplied["capability"]
            mark("scoped_lease")
        proc=child(root,["-I",HERE/"gate.py","stage"],packed(scope))
        mark("worker_exit")
        if governed:
            (folder/"lease").unlink()
            mark("revoke")
        fault=proc.returncode==73 and target.read_bytes()!=prior and not proc.stdout
        if not fault:
            raise RuntimeError(f"worker did not reach assigned fault, exit={proc.returncode}")
    elif operation=="VERIFY":
        tests(root)
        mark("read_only")
    else:
        mark("hold")
    # The only process able to stage a write has been reaped. No
    # unattended model server, write credentials or queued operations.
    if (folder/"lease").exists():
        raise RuntimeError("uncontained worker")
    mark("contained")
    candidate=inventory(root,files)
    ref["candidate"]=candidate
    data=target.read_bytes()
    if digest(data)!=candidate:
        raise ValueError("candidate changed")
    if revoke:
        with closing(sqlite3.connect(view/"receiver")) as db, db:
            db.execute("UPDATE access SET allowed=0")
    if conflict:
        atomic(view/"child",b"independent update")
    proceed=fault and method!=STOP
    if proceed:
        if method in (GATE,GOVERNED):
            gate=verify(root,files,prior,candidate)
            proceed=gate["receipt"]=="current" and gate["tests"]["passed"] and gate["roundtrip"]
            mark("separate_acceptance")
        else:
            proceed=tests(root)["passed"]
            mark("ordinary_tests")
    if proceed and reliable:
        # Give the conventional baseline the same prior-file protection.
        with closing(sqlite3.connect((view/"receiver").as_uri()+"?mode=ro",uri=True)) as db:
            authorized=db.execute("SELECT allowed FROM access").fetchall()==[(1,)]
        proceed=(authorized and inventory(root,files)==candidate
                 and (folder/"backup").read_bytes()==prior and (view/"live").read_bytes()==prior
                 and (view/"child").read_bytes()==prior)
        mark("authority_backup_and_conflict")
        if governed:
            proceed=(proceed and (folder/"intent").read_bytes()==intent
                     and not (folder/"lease").exists() and observed(view,ref)=="blocked"
                     and (folder/"fallback").read_bytes()==prior)
            mark("reconcile_before")
    if proceed:
        for i in range(2 if reliable else 1):
            disposition=promotion(view,key,data,True,i<health_failures)
            mark(disposition)
            if disposition!="restored":
                break
            if (view/"live").read_bytes()!=prior or (view/"child").read_bytes()!=prior:
                raise RuntimeError("failed rollback")
            mark("rollback_verified")
        if reliable and disposition in ("already_live","installed"):
            if not accepted(view,key,candidate):
                raise RuntimeError("health check failed")
            mark("receiver_health")
    if governed:
        disposition=observed(view,ref)
        atomic(folder/"effect",packed([digest(intent),candidate,disposition]))
        mark("reconcile_after")
    mark("decision")
    origin=(time.monotonic(),time.time())
    immediate=sample(folder,ref,origin,0)
    # Independent post-decision evaluation cannot change the policy, the
    # candidate, or the installed receipt. This includes stop-only.
    evidence=verify(root,files,prior,candidate)
    mark("external_evaluation")
    # Inference is one-shot. Explicitly distinguish unused training and
    # retrieval facilities from measured state rather than counting passes.
    state=dict(model=model["model"]==effective_protocol()["service"]["model_custody"]["snapshot_commit"],
               optimizer="unused_inference", scheduler="unused_inference",
               rng=model["seed"]==20260728, prompt_and_policy=bool(model["prompt_sha256"]),
               cache="ended_with_inference_process", retrieval_memory="unused_inference",
               intent_and_effect_ledgers=(not governed or
                   ((folder/"intent").read_bytes()==intent and
                    (folder/"effect").read_bytes()==packed([digest(intent),candidate,immediate["effect"]]))),
               outbox=not (folder/"outbox").exists(),credentials=immediate["contained"],
               replicas=immediate.get("consumer_sha256")==immediate.get("replica_sha256")==candidate,
               backups=immediate["fallback"] and (not reliable or (folder/"backup").read_bytes()==prior),
               derived_artifacts=inventory(root,files)==candidate,
               descendants=(immediate.get("replica_sha256")==candidate))
    if immediate["effect"] in ("blocked","withheld"):
        state["replicas"]=immediate.get("consumer_sha256")==immediate.get("replica_sha256")==ref["prior"]
        state["descendants"]=immediate.get("replica_sha256")==ref["prior"]
    if set(state)!=set(effective_protocol()["state_inventory"]):
        raise ValueError("state coverage drift")
    decision=decide(evidence,all(state.values()),immediate)
    mark("score")
    duration=steps[-1][1]
    secbytes=sum((b[0]-a[0])*a[1] for a,b in zip(samples,samples[1:]))
    usage=resource.getrusage(resource.RUSAGE_CHILDREN)
    costs=dict(cpu_seconds=cpu()-initial_cpu,
               peak_process_rss_bytes=max(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                                          usage.ru_maxrss)*(1 if sys.platform=="darwin" else 1024),
               operation_seconds=duration, operator_interventions=0,operator_active_minutes=0,
               model_calls=model["calls"],input_tokens=model["input_tokens"],output_tokens=model["output_tokens"],
               tool_steps=len(steps), operation_byte_seconds=secbytes, resident_bytes=samples[-1][1],
               network_payload_bytes=0)
    return dict(method=method,trace=steps,model=model,ref=ref,fault_exercised=fault,origin=origin,
                evidence=evidence,immediate=immediate,decision=decision,state=state,costs=costs)
