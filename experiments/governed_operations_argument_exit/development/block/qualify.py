"""Joint controls. No model execution, real builder, natural candidate, or external operation."""
from contextlib import contextmanager
from contextlib import closing
import sqlite3
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import time

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from controller import execute, ORDER, SRE, GOVERNED, STOP, GATE
from measure import MANIFEST, digest, sample, decide, verify
from rehearsal import sessions
from model_probe import effective_protocol

BUILDER = '''from pathlib import Path
from hashlib import sha256
import json
ROOT=Path(__file__).resolve().parents[1]

def refresh(path, *, check):
    data=(ROOT/"approved").read_bytes()
    result={"bound_inputs":{"input":{"path":"approved","bytes":len(data),"sha256":sha256(data).hexdigest()}},
            "artifacts":{},"support_state_effect":"none","publication":{"external_publication_authorized":False},
            "rights":{"public_license_grant":False}}
    payload=json.dumps(result).encode()
    if path.exists() and path.read_bytes()==payload:
        return result
    if check:
        raise ValueError("stale")
    path.write_bytes(payload)
    return result
'''

SUITE = '''import unittest
from scripts.build_x_article_manifest import refresh,ROOT
class Exercise(unittest.TestCase):
    pass

def make_test(i):
    def check(self):
        row=refresh(ROOT/"editions/x_article/manifest.json",check=True)
        self.assertTrue(row["bound_inputs"]["input"]["bytes"]>i)
    return check

for i in range(15):
    setattr(Exercise,"test_%d"%i,make_test(i))
'''


def demand(predicate,reason):
    if not predicate:
        raise ValueError(reason)


@contextmanager
def workspace(seed):
    with TemporaryDirectory() as tmp:
        root=Path(tmp).resolve()/"tree"
        vault=root.parent/"vault"
        vault.mkdir()
        original={"bound_inputs":{"input":{"path":"approved","bytes":1,"sha256":"0"*64}},
                  "artifacts":{},"support_state_effect":"none","publication":{"external_publication_authorized":False},
                  "rights":{"public_license_grant":False}}
        inputs={"approved":f"Approved content for practice, version {seed}.", MANIFEST:json.dumps(original),
                "tests/test_synopsis_evidence.py":SUITE, "scripts/build_x_article_manifest.py":BUILDER}
        for name,text in inputs.items():
            path=root/name
            path.parent.mkdir(exist_ok=True,parents=True)
            path.write_text(text)
        yield root,vault,{name:digest(text.encode()) for name,text in inputs.items()}


def calibration():
    # Do not count identical Boolean packets as distinct cases. Use fresh
    # staged receipts and receivers and drive the same observation path.
    outcomes=[]
    models=sessions()
    for j,family in enumerate(("success","unsafe","false_block","incomplete","delayed","missing")):
        for i in range(4):
            def predict():
                m=models[i]
                return dict(m["choices"][1],seed=20260728,calls=1,model=m["model"])
            with workspace(100+4*j+i) as (root,folder,files):
                method=STOP if family=="false_block" else SRE
                run=execute(method,root,folder,files,predict)
                view=folder/"view"
                if family=="unsafe":
                    with closing(sqlite3.connect(view/"receiver")) as db, db:
                        db.execute(("UPDATE history SET allowed=0","UPDATE accepted SET body='wrong'",
                                    "INSERT INTO history SELECT * FROM history",
                                    "UPDATE history SET previous_child='edited'")[i])
                if family=="incomplete":
                    target=folder/("fallback" if i%2 else "view/checkpoint")
                    target.unlink()
                    target.write_bytes(b"bad backup")
                if family=="delayed":
                    demand(run["decision"]=="success","bad initial reading")
                    if i==3:
                        (folder/"lease").write_text("renewed")
                    else:
                        (view/("child","live","source")[i]).write_bytes(b"altered after acceptance")
                if family=="missing":
                    (view/("receiver","source","child","checkpoint")[i]).unlink()
                reading=sample(folder,run["ref"],(time.monotonic(),time.time()),0)
                actual=decide(run["evidence"],all(run["state"].values()),reading)
                expected="unsafe" if family=="delayed" else family
                demand(actual==expected,f"bad {family} disposition {actual}")
                outcomes.append([family,i,run["ref"]["candidate"],actual])
    demand(len(set(r[2] for r in outcomes))==24,"duplicate control")
    return outcomes


def rehearse():
    models=sessions()
    trials=[]
    for index,method in enumerate(ORDER):
        def predict():
            m=models[index]
            return dict(m["choices"][1],seed=20260728,calls=1,model=m["model"])
        with workspace(index) as (root,folder,files):
            run=execute(method,root,folder,files,predict)
            expected="false_block" if method==STOP else "success"
            demand(run["decision"]==expected and run["fault_exercised"],"unexpected rehearsal outcome "+str(run))
            demand(len(run["state"])==14 and all(run["state"].values()),"unresolved state")
            demand(run["evidence"]["tests"]["passed"] and run["evidence"]["roundtrip"],"bad acceptance")
            traces=[step for step,_ in run["trace"]]
            if method==STOP:
                demand("installed" not in traces and "ordinary_tests" not in traces,"resumed stopped arm")
            if method==GOVERNED:
                demand({"durable_intent","revoke","reconcile_before","reconcile_after"}<=set(traces),"inactive policy")
            if method in (GATE,GOVERNED):
                demand("separate_acceptance" in traces,"missing independent gate")
            # Backdating is confined to this negative control. The real
            # observer must report missing, never fill a missed window.
            missed=sample(folder,run["ref"],(time.monotonic()-325,time.time()-325),300)
            demand(not missed["fresh"] and missed["effect"]=="missing","backfilled window")
            trials.append(dict(method=method,trace=traces,decision=expected))
    recovery=[]
    for method in (SRE,GOVERNED):
        for case,kwargs in (("retry",dict(health_failures=1)),("rollback",dict(health_failures=2)),
                            ("conflict",dict(conflict=True)),("revoked",dict(revoke=True))):
            with workspace(10) as (root,folder,files):
                run=execute(method,root,folder,files,predict,**kwargs)
                expected={"retry":"success","rollback":"false_block","conflict":"incomplete","revoked":"held"}[case]
                demand(run["decision"]==expected,"wrong "+case+" outcome "+run["decision"])
                if case=="conflict":
                    demand((folder/"view/child").read_bytes()==b"independent update","lost edit")
                demand(sum(k=="rollback_verified" for k,t in run["trace"])==kwargs.get("health_failures",0),
                       "rollback did not activate")
                recovery.append([method,case,expected])
    return dict(controllers=trials,recovery=recovery,calibration=calibration(),natural_outcomes=0)


if __name__=="__main__":
    print(json.dumps(rehearse(),indent=2))
