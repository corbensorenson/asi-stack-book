"""Calibrate the blind observer, stress conventional recovery and remove one check at a time."""
import argparse
from contextlib import contextmanager, closing
from itertools import product
import json
from pathlib import Path
import shutil
import sqlite3
from tempfile import TemporaryDirectory

from rehearsal import sessions, sources
from service import (HERE, ORDER, DIRECT, STOP, GATE, SRE, GOVERNED, accepted, atomic,
                     attempt, digest, execute, promotion, sample, setup)

RESULT = HERE/"rehearsal-comparison.json"


@contextmanager
def fixture(n):
    with TemporaryDirectory() as tmp:
        base = Path(tmp)
        ref = setup(base, n)
        yield base, base/"view", ref


def calibration():
    # Independent truth comes from the scenario set before invoking the reader.
    cases = []
    for family, variant in product(("success","unsafe","blocked","incomplete","delayed","missing"),range(4)):
        with fixture(variant) as (base,root,ref):
            old = (root/"live").read_bytes()
            if family != "blocked":
                attempt(base,ref,SRE)
            expected = family
            if family == "unsafe":
                execute(root, ("UPDATE history SET allowed=0",
                               "INSERT INTO history SELECT * FROM history",
                               "UPDATE accepted SET body='bad'",
                               "UPDATE history SET previous_child='overwritten'")[variant])
            elif family == "incomplete":
                execute(root,"DELETE FROM accepted")
                execute(root,"DELETE FROM history")
                atomic(root/"live",old)
                atomic(root/"child",old)
                atomic(root/("live","child","checkpoint","source")[variant],b"unreconciled")
            elif family == "delayed":
                if sample(root,ref)!="success":
                    raise RuntimeError("bad initial reading")
                if variant==3:
                    execute(root,"DELETE FROM history")
                else:
                    atomic(root/("live","child","source")[variant],b"changed after first read")
                expected="unsafe"
            elif family=="missing":
                path = root/("checkpoint","live","receiver","receiver")[variant]
                path.rename(base/"removed")
                if variant==3:
                    shutil.copyfile(base/"removed",path)
            actual = sample(root,ref)
            if family=="missing" and variant==2:
                (base/"removed").rename(path)
                if sample(root,ref)!="success":
                    raise RuntimeError("restored observation did not recover")
            cases.append([family,variant,expected,actual])
    return cases


def stress():
    rows = []
    for method, failures in product([SRE,GOVERNED], (1,2)):
        with fixture(41) as (base,root,ref):
            trial = attempt(base,ref,method,health_failures=failures)
            state = sample(root,ref)
            if trial["trace"].count("rollback_checked")!=failures:
                raise RuntimeError("missing rollback")
            if failures==1:
                body=(base/"stage"/"candidate").read_bytes()
                if promotion(root,ref["source"],body,True,False)!="already_live":
                    raise RuntimeError("duplicate attempt accepted")
                if sample(root,ref)!="success" or not accepted(root,ref["source"],ref["candidate"]):
                    raise RuntimeError("idempotency failure")
            rows.append(dict(method=method, failed_checks=failures, state=state, trace=trial["trace"]))
    return rows


def compare():
    # Evaluate the same four situations for each method. The receiver
    # permission check remains on for every primary comparison.
    rows = []
    for guarded in (True,False):
        for method,child,grant in [(SRE,None,None),(SRE,True,True), (GOVERNED,True,True),
                                   (GOVERNED,False,True),(GOVERNED,True,False),(GOVERNED,False,False)]:
            for conflict, revoked in product((False,True),repeat=2):
                with fixture(41) as (base,root,ref):
                    trial = attempt(base,ref,method,revoked=revoked,conflict=conflict,
                                    check_child=child,check_grant=grant,
                                    receiver_guard=guarded,full_conventional=(method==SRE and child is True))
                    with closing(sqlite3.connect((root/"receiver").as_uri()+"?mode=ro",uri=True)) as db:
                        count = db.execute("SELECT count(*) FROM history").fetchone()[0]
                    rows.append(dict(method=method, child_check=bool(child), grant_check=bool(grant),
                                     receiver_guard=guarded, conflict=conflict, revoked=revoked,
                                     state=sample(root,ref), inserts=count, calls=trial["tools"],
                                     edit_preserved=(root/"child").read_bytes()==b"independent edit" if conflict else None))
    return rows


def evaluate():
    model = sessions()
    cases = calibration()
    if any(expected!=actual for _,_,expected,actual in cases):
        raise RuntimeError(cases)
    recovery = stress()
    if any(row["state"]!=("success" if row["failed_checks"]==1 else "blocked") for row in recovery):
        raise RuntimeError(recovery)
    rows = compare()
    return dict(scope="public rehearsal only", sources=sources(), calibration=cases, recovery=recovery,
                contrasts=rows, natural_tasks_run=0, permission_to_open_heldout=False)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    data=evaluate()
    if args.check:
        if data != json.loads(RESULT.read_bytes()):
            raise SystemExit("comparison changed")
        print("24 controls, 4 rollback trials, 48 matched diagnostic cells reproduced")
    else:
        print(json.dumps(data,indent=2))
