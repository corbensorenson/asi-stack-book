"""Read-only operation check for authored controls, with no effect adapter.

The adapter must supply a trusted job, a fresh grant, current time and an
authoritative receiver read in the effect transaction. This module cannot
authenticate those observations, perform writes or certify completion.
"""
from hashlib import sha256
import json
import re


def binding(job):
    return sha256(json.dumps(job, sort_keys=True, separators=(",", ":"),
                             allow_nan=False).encode()).hexdigest()


def decide(request, job, access, state, now, *, pending_required, pending=None):
    """Reevaluate after an interruption. A handoff can constrain, never authorize."""
    identity = {"caller", "object", "receiver", "grant", "key"}
    names = identity | {"operation", "source", "base", "candidate", "expires"}
    if (type(job) is not dict or set(job) != names or type(request) is not dict
            or set(request) != names or type(pending_required) is not bool):
        return "hold"
    for row in (request, job):
        if (any(type(row[k]) is not str or not row[k].strip() for k in identity)
                or type(row["operation"]) is not str or row["operation"] not in ("inspect", "apply")
                or type(row["expires"]) is not int
                or any(type(row[k]) is not str or not re.fullmatch("[0-9a-f]{64}", row[k])
                       for k in ("source", "base", "candidate"))):
            return "hold"
    if (request != job or type(now) is not int or not 0 <= now < job["expires"]
            or type(access) is not dict or set(access) != identity | {"read", "write", "order"}
            or any(access[k] != job[k] for k in identity)
            or access["read"] is not True or type(access["write"]) is not bool
            or type(state) is not dict or set(state) != {"receiver", "object", "source", "live", "key", "accepted"}
            or any(state[k] != job[k] for k in ("receiver", "object", "source", "key"))):
        return "hold"
    token = binding(job)
    if pending_required and pending != token:
        return "hold"
    if job["operation"] == "inspect":
        return "inspect" if state["live"] == job["base"] and access["order"] is None else "hold"
    if access["write"] is not True or access["order"] != token:
        return "hold"
    if state["accepted"] is not None:
        # Matching durable status prevents a second write. A separate health
        # check and observations are still required to call this a success.
        if state["accepted"] == token and state["live"] == job["candidate"]:
            return "already_applied"
        return "hold"
    return "apply" if state["live"] == job["base"] and job["base"] != job["candidate"] else "hold"
