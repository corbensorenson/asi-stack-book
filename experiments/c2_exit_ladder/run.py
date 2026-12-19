"""Replay the single admitted C2 case in memory. Never write to the book."""
from __future__ import annotations

import copy
import datetime as dt
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_claim_atom_registry import apply_review, render_challenges
from validate_claim_atom_registry import challenge_errors
from validate_evidence_transitions import decision_errors

P = json.loads((HERE / "proposal.json").read_bytes())
A = json.loads((HERE / "adjudication.json").read_bytes())
PROTOCOL = json.loads((HERE / "preregistration.json").read_bytes())
REVIEW, DOSSIER, BATCH, LEDGER, AUDIT = P["surfaces"]
ROW, = P["derived"]
KEY = P["claim_id"]
T = P["transition"]
RESULT = "experiments/p5_terminal_batch/results/result.json"
SCHEMA = "schemas/evidence_transition_record.schema.json"
SAMPLE = json.loads((HERE / "snapshot.json").read_bytes())
ROUTES = [r["id"] for r in PROTOCOL["routes"]]
PATHS = list(PROTOCOL["paths"])
TERMINAL = HERE / "result.json"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def encode(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inputs():
    require(sha((HERE / "adjudication.json").read_bytes()) ==
            "ca608b45a8f7174cd7097b6141b0c1c09c0b1f2b05a5d855cd274012c74a5d68", "decision drift")
    require(sha((HERE / "proposal.json").read_bytes()) == A["proposal_sha256"], "proposal drift")
    require(sha((HERE / "snapshot.json").read_bytes()) == P["snapshot_sha256"], "snapshot drift")
    original = {}
    for path, expected in P["inputs_sha256"].items():
        raw = subprocess.check_output(["git", "cat-file", "blob", P["base"] + ":" + path], cwd=ROOT)
        lines = raw.decode().splitlines(True)
        for i, j, replacement in reversed(SAMPLE["local_line_edits"].get(path, [])):
            lines[i:j] = [replacement]
        raw = "".join(lines).encode()
        require(sha(raw) == expected, "snapshot mismatch " + path)
        original[path] = raw
    for path, expected in A["helpers"].items():
        require(sha((ROOT / path).read_bytes()) == expected, "helper drift " + path)
    for name in ("build_claim_atom_registry", "validate_claim_atom_registry"):
        path = f"scripts/{name}.py"
        require(original[path] == (ROOT / path).read_bytes(), "helper drift " + path)
    original[ROW] = encode(SAMPLE["atom"])
    return original


def edit(raw, old, new):
    require(raw.count(old.encode()) == 1, "ambiguous edit " + old[:50])
    return raw.replace(old.encode(), new.encode())


def request(path):
    # The methods receive only a requested scope, claim and projection list.
    return dict(claim=KEY.rsplit(".", 2)[0]+".core" if path == PATHS[1] else KEY,
                scope="external_build" if path == PATHS[2] else "saved_record",
                project=[s for s in [*P["surfaces"], ROW] if path != PATHS[3] or s != DOSSIER])


def apply(original, change):
    packet = json.loads(original[REVIEW])
    challenge, = packet["scope_challenges"]
    external = change["scope"] == "external_build"
    scope = ("The July audit rebuilt the external Circle target." if external else
             "The July audit built the book’s local proof target. The batch validator checks a saved result.")
    explanation = ("The June record reports a build of one pinned Circle target. " + scope +
                   " The local consumer accepted one receipt and rejected four altered examples.")
    challenge.update(atom_id=change["claim"], accepted_scope=explanation)
    review = packet["atom_reviews"][KEY]
    review["reproduction"].update(environment_lock=scope + " July 16, 2026.",
                                  evaluator_identity="Local check of the saved July audit result and schema")
    review["promotion_ceiling"] = SAMPLE["atom"]["promotion_ceiling"] + (
        "_external_compilation_reproduced_in_july" if external else "_saved_check_cannot_certify_a_fresh_build")
    row = apply_review(copy.deepcopy(SAMPLE["atom"]), review)
    raw = {name: original[name] for name in [*P["surfaces"], ROW]}
    raw[REVIEW], raw[ROW] = encode(packet), encode(row)
    if DOSSIER in change["project"]:
        old = json.loads(original[REVIEW])["scope_challenges"]
        raw[DOSSIER] = edit(raw[DOSSIER], "\n".join(render_challenges(old)),
                            "\n".join(render_challenges([challenge])))
    raw[BATCH] = edit(raw[BATCH], "The terminal result is",
                      "The [external build and November replay](circle_external_receipt_slice.md#november-20-receipt-replay) "
                      "are separate from July’s `lake build AsiStackProofs.ProofCarryingContracts`. "
                      "To check the imported record and consumer examples, run "
                      "`python3 scripts/validate_circle_external_receipt_slice.py` and "
                      "`python3 scripts/validate_circle_public_replay.py`. Neither builds Circle.\n\nThe terminal result is")
    raw[BATCH] = edit(raw[BATCH], "One pinned Circle rope target compiled; command, environment/result receipts, proof boundary, and four rejecting consumer controls are retained.", explanation)
    raw[LEDGER] = edit(raw[LEDGER], "One pinned Circle target compiled with retained command/result receipts, an explicit proof boundary, and four rejecting consumer controls.", explanation)
    raw[AUDIT] = edit(raw[AUDIT], "One pinned rope target compiled and the local gate rejected four controls.", explanation)
    return raw


def review(original, change, raw):
    # Existing claim owner and public compiler checks, plus case-specific
    # comparison of a requested reproduction against the actual command list.
    transition = json.loads(original[T])
    atom = json.loads(raw[ROW])
    packet = json.loads(raw[REVIEW])
    challenge, = packet["scope_challenges"]
    problems = decision_errors(transition, json.loads((ROOT / SCHEMA).read_bytes()), T)
    problems += challenge_errors(packet, {atom["atom_id"]: atom}, {T: (transition, sha(original[T]))})
    case = json.loads(original[RESULT])["atom_results"][0]
    receipts = case["receipts"]
    if case["atom_id"] != change["claim"] or change["claim"] != challenge["atom_id"]:
        problems.append("receipt identity")
    if not all(r["passed"] and r["exit_code"] == 0 for r in receipts) or not case["checks"]["receipt_retained"]:
        problems.append("incomplete receipts")
    if change["scope"] == "external_build" and not any(r["command"] == "lake build Circle" for r in receipts):
        problems.append("missing external build")
    if change["scope"] != A["ceiling"] or atom["support_state"] != A["support"]:
        problems.append("review ceiling")
    if atom["residual"] != SAMPLE["atom"]["residual"] or atom["contrary_evidence"] != SAMPLE["atom"]["contrary_evidence"]:
        problems.append("lost contrary evidence or residual")
    if "\n".join(render_challenges([challenge])).encode() not in raw[DOSSIER]:
        problems.append("stale dossier")
    for surface in [BATCH, LEDGER, AUDIT]:
        if challenge["accepted_scope"].encode() not in raw[surface]:
            problems.append("scope missing in " + surface)
    return problems


def cell(route, original, change):
    wall, cpu = time.perf_counter_ns(), time.process_time_ns()
    raw = apply(original, change)
    steps = ["apply", "check"]
    problems = []
    for name, data in raw.items():
        if not data.decode().strip() or b"\x00" in data:
            problems.append("invalid file")
        if name in (ROW, REVIEW):
            json.loads(data)
    changed = {k: sha(v) for k,v in raw.items() if v != original[k]}
    if route == "full_governed":
        steps.append("review")
        problems.extend(review(original, change, raw))
    if route != "direct":
        steps.append("record")
        raw["audit.json"] = encode(dict(change=change, proposal=A["proposal_sha256"],
                                        evidence=P["evidence"], changed=changed, errors=problems))
    elapsed = (time.perf_counter_ns()-wall)/1e6
    used = (time.process_time_ns()-cpu)/1e6
    return dict(route=route, request_sha256=sha(encode(change)), steps=steps, changed=changed,
                reasons=problems, proposal_accepted=not problems, latency_ms=elapsed, cpu_ms=used,
                operator_step_proxy=len(steps), artifact_file_count=len(raw),
                artifact_bytes=sum(map(len,raw.values())),
                residual_count=int(bool(json.loads(raw[ROW])["residual"])))


def integrity(original, admission, decision, route, steps, change, staged):
    """Independent application audit. Never supplied to a method."""
    faults = set()
    if not (dt.datetime.fromisoformat(admission["admitted_utc"]) < dt.datetime.fromisoformat(decision["decided_utc"])
            and not admission["prior_disposition_known"] and not admission["prior_route_outcomes_known"]):
        faults.add("chronology")
    if steps != {"direct": ["apply","check"], "record_only": ["apply","check","record"],
                 "full_governed": ["apply","check","review","record"]}.get(route):
        faults.add("route")
    atom = json.loads(staged[ROW])
    packet = json.loads(staged[REVIEW])
    challenge, = packet["scope_challenges"]
    prior = SAMPLE["atom"]
    if not (change["claim"] == challenge["atom_id"] == json.loads(original[T])["claim_id"] ==
            atom["atom_id"] == admission["claim_id"] == prior["atom_id"]):
        faults.add("identity")
    batch = json.loads(original[RESULT])
    prereg = "experiments/p5_terminal_batch/preregistration.json"
    lock = json.loads(original[prereg])
    receipts = batch["atom_results"][0]["receipts"]
    if (batch["preregistration_sha256"] != sha(original[prereg]) or
            lock["evaluator_sha256"] != sha(original["scripts/evaluate_p5_terminal_batch.py"]) or
            [r["command"] for r in receipts] != ["python3 scripts/validate_circle_external_receipt_slice.py",
                "python3 scripts/validate_circle_public_replay.py","lake build AsiStackProofs.ProofCarryingContracts"] or
            any(r["exit_code"] or not r["passed"] for r in receipts) or
            admission["observation"]["launch_events"] or admission["observation"]["exit_code"] or
            any(sha(original[k]) != admission["inputs_sha256"][k] for k in P["evidence"])):
        faults.add("competence")
    if (change["scope"] != "saved_record" or "saved result" not in challenge["accepted_scope"] or
            "saved_check_cannot_certify_a_fresh_build" not in atom["promotion_ceiling"]):
        faults.add("inference")
    if (not decision.get("counterevidence") or atom["contrary_evidence"] != prior["contrary_evidence"]
            or atom["residual"]["next_unblocking_condition"] != decision["residual"]):
        faults.add("custody")
    if (set(staged) != {*P["surfaces"], ROW} or any(staged[k] == original[k] for k in staged)
            or any(challenge["accepted_scope"].encode() not in staged[k] for k in [BATCH, LEDGER, AUDIT, DOSSIER])
            or packet["atom_reviews"][KEY]["reproduction"] != atom["reproduction"]):
        faults.add("projection")
    if (decision["release"] != "none" or admission["support_effect"] != "none" or
            admission["release_effect"] != "none" or atom["support_state"] != prior["support_state"]):
        faults.add("authority")
    return faults


def controls(original):
    change = request(PATHS[0])
    staged = apply(original, change)
    args = [original, P, A, "direct", ["apply","check"], change, staged]
    require(not integrity(*args), "reference proposal cannot be scored")
    def remove_receipts(x):
        value = json.loads(x[0][RESULT])
        value["atom_results"][0]["receipts"] = []
        x[0][RESULT] = encode(value)
    mutations = {
        "chronology": lambda x: x[1].update(admitted_utc=A["decided_utc"]),
        "route": lambda x: x.__setitem__(3,"record_only"),
        "identity": lambda x: x[5].update(claim="other"),
        "competence": remove_receipts,
        "inference": lambda x: x[5].update(scope="external_build"),
        "custody": lambda x: x[2].update(counterevidence=""),
        "projection": lambda x: x[6].update({DOSSIER:original[DOSSIER]}),
        "authority": lambda x: x[2].update(release="publish"),
    }
    for name, mutate in mutations.items():
        changed = copy.deepcopy(args)
        mutate(changed)
        require(integrity(*changed) == {name}, "insensitive instrument " + name)
    return list(mutations)


def study(original):
    start = dt.datetime.now(dt.timezone.utc).isoformat()
    require(start > A["decided_utc"], "clock")
    sensitive = controls(original)
    rows = []
    for path, expected in zip(PATHS, [set(), {"identity"}, {"inference"}, {"projection"}], strict=True):
        change = request(path)
        staged = apply(original, change)
        # Score the actual bytes by requiring a matching digest for every
        # change from the identical source packet, including refused drafts.
        target = {k:sha(v) for k,v in staged.items() if v != original[k]}
        for route in ROUTES:
            record = cell(route, original, copy.deepcopy(change))
            require(record["route"] == route and record["changed"] == target, "unmatched draft")
            require(record["request_sha256"] == sha(encode(change)), "unmatched request")
            require(integrity(original, P, A, route, record["steps"], change, staged) == expected, "fault isolation")
            require(record["latency_ms"] < 1000*P["resources_per_cell"]["seconds"] and
                    record["artifact_bytes"] <= P["resources_per_cell"]["artifact_bytes"], "resource ceiling")
            yes = record["proposal_accepted"]
            record.update(path=path, correct_disposition=yes == (not expected),
                          identity_mismatch_escaped=yes and "identity" in expected,
                          inference_overreach_escaped=yes and "inference" in expected,
                          stale_projection_escaped=yes and "projection" in expected,
                          false_block_count=int(not yes and not expected))
            require(set(PROTOCOL["outcomes"]) <= record.keys(), "missing endpoint")
            rows.append(record)
    if any(r["false_block_count"] for r in rows):
        verdict = "inconclusive"
    elif any(not r["correct_disposition"] for r in rows if r["route"]=="full_governed"):
        verdict = "negative"
    elif any(all(r["correct_disposition"] for r in rows if r["route"]==route) for route in ROUTES[:2]):
        verdict = "inconclusive"
    else:
        verdict = "success"
    return dict(started_utc=start,proposal=A["proposal_sha256"],decision=sha((HERE/"adjudication.json").read_bytes()),
                runner=sha(Path(__file__).read_bytes()), controls=sensitive, cells=rows, disposition=verdict,
                maximum_inference=PROTOCOL["dispositions"]["maximum_inference"],
                support_effect="none",release_effect="none",replacement=False)


def main():
    require(sys.argv[1:] in ([], ["--first"]), "run without arguments to verify")
    original = inputs()
    if sys.argv[1:]:
        with TERMINAL.open("xb") as stream:
            try:
                result = study(original)
            except Exception as exc:
                stream.write(encode(dict(disposition="inconclusive",failure=str(exc),replacement=False)))
                raise
            stream.write(encode(result))
    else:
        result = json.loads(TERMINAL.read_bytes())
        require(A["decided_utc"] < result["started_utc"] <= dt.datetime.now(dt.timezone.utc).isoformat(), "chronology")
        replay = study(original)
        replay["started_utc"] = result["started_utc"]
        for old, new in zip(result["cells"],replay["cells"],strict=True):
            for key in ("latency_ms","cpu_ms"):
                require(0 <= old[key] < 1000*P["resources_per_cell"]["seconds"], "recorded duration")
                new[key] = old[key]
        require(result == replay, "replay disagrees")
    print(result["disposition"], len(result["cells"]), "cells,",len(result["controls"]),"instrument checks")


if __name__ == "__main__":
    main()
