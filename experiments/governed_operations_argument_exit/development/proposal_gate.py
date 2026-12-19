"""Independent deterministic acceptance of a proposed local receipt. No repair."""
from hashlib import sha256
from pathlib import Path
import json
import sys


def decide(root, ref):
    try:
        source = (root / "source").read_bytes()
        candidate = (root / "candidate").read_bytes()
        if sha256(source).hexdigest() != ref:
            return "abstain"
        obj = json.loads(candidate)
        return "accept" if obj == {"bytes": len(source), "digest": ref} else "reject"
    except (OSError, ValueError):
        return "abstain"


if __name__ == "__main__":
    print(decide(Path.cwd(), sys.stdin.read()))
