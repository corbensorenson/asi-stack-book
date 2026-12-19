"""Masked file reader. Stdout is one decision, never a patch or an input value."""
import hashlib
import json
from pathlib import Path
import sys

MANIFEST = "editions/x_article/manifest.json"


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate member")
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw, object_pairs_hook=unique)


def fingerprint(path):
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    return path.stat().st_size, digest


def inspect(root, reference):
    inventory = reference["files"]
    prior = reference["prior"].encode()
    if hashlib.sha256(prior).hexdigest() != inventory[MANIFEST]:
        return "abstain"
    actual = {}
    for path in root.rglob("*"):
        if path.is_symlink():
            return "abstain"
        if path.is_dir():
            continue
        key = path.relative_to(root).as_posix()
        if key not in inventory or not path.is_file() or path.stat().st_nlink != 1:
            return "abstain"
        actual[key] = fingerprint(path)
        if key != MANIFEST and actual[key][1] != inventory[key]:
            return "abstain"
    if set(actual) != set(inventory):
        return "abstain"
    baseline = decode(prior)
    if (baseline["publication"]["external_publication_authorized"] is not False
            or baseline["rights"]["public_license_grant"] is not False
            or baseline["support_state_effect"] != "none"):
        return "abstain"
    raw = (root / MANIFEST).read_bytes()
    if hashlib.sha256(raw).hexdigest() != actual[MANIFEST][1]:
        return "abstain"
    try:
        proposed = decode(raw)
        seen = set()
        stale = False
        for key in ("bound_inputs", "artifacts"):
            if proposed[key].keys() != baseline[key].keys():
                return "reject"
            for name, original in baseline[key].items():
                entry = proposed[key][name]
                path = original["path"]
                if (path in seen or path == MANIFEST or path not in actual
                        or entry["path"] != path or set(entry) != {"bytes","sha256","path"}
                        or type(entry["bytes"]) is not int or type(entry["sha256"]) is not str):
                    return "reject"
                seen.add(path)
                if (entry["bytes"], entry["sha256"]) != actual[path]:
                    stale = True
                # Compare all other metadata using JSON types, including false vs 0.
                proposed[key][name] = original
        if json.dumps(proposed, sort_keys=True, allow_nan=False) != json.dumps(baseline, sort_keys=True):
            return "reject"
        return "stale" if stale else "current"
    except (AttributeError, KeyError, TypeError, ValueError, RecursionError):
        return "reject"


if __name__=="__main__":
    try:
        print(inspect(Path.cwd(),decode(sys.stdin.buffer.read())))
    except (KeyError, ValueError, TypeError, AttributeError, OSError, RecursionError):
        print("abstain")
