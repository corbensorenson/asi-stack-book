"""Equal-chance final review. Reuse the archived simulator in a private module."""
import argparse
import gzip
import json
import math
import statistics
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ARCHIVE = "e134d2e76376803523bbee9edaa2fa9e3dbf1bcc7cd9c1371b4ef836e84d2723"


def load_archive():
    path = ROOT / "oversight.py"
    code = path.read_bytes()
    if sha256(code).hexdigest() != ARCHIVE:
        raise ValueError("oversight.py does not match the archived simulator")
    module = module_from_spec(spec_from_file_location("archived_review", path))
    exec(compile(code, str(path), "exec"), vars(module))
    return module


sim = load_archive()
original = sim.review


def review(policy, draws):
    if policy != "mixed":
        return original(policy, draws)
    u = draws[0][1]
    if type(u) not in (float, int) or not 0 <= u < 1:
        raise ValueError("final draw must be in [0, 1)")
    pair = original(policy, draws)[1:3]
    remaining = [i for i in range(1, 10) if i not in pair]
    return [0, *pair, remaining[int(7 * u)]]


sim.review = review

def decisions(data):
    """Apply the recovery guard on unrounded differences at both prices."""
    by_policy = {arm[-1]: [sim.metrics(r) for r in data["runs"][str(i)]]
                 for i, arm in enumerate(sim.ARMS) if arm[:3] == sim.PRIMARY}
    result = {}
    for field in ("loss1", "loss10"):
        def loss(policy):
            return statistics.mean(row[field] for row in by_policy[policy])

        eligible = ["lottery"]
        for name in ("targeted", "mixed"):
            pairs = list(zip(by_policy[name], by_policy["lottery"], strict=True))
            delta = [a[field] - b[field] for a, b in pairs]
            upper = statistics.mean(delta) + 2 * statistics.stdev(delta) / math.sqrt(len(delta))
            if upper < 0 and sum(a["restore"] - b["restore"] for a, b in pairs) >= 0:
                eligible.append(name)
        result[field] = {"immediate": min(by_policy, key=loss), "guarded": min(eligible, key=loss)}
    return result


def encode(value):
    return (json.dumps(value, separators=(",", ":"), allow_nan=False) + "\n").encode()


def replay():
    data = sim.simulate()
    report = dict(law="fresh-uniform-v2", scope="retrospective simulation",
                  primary=decisions(data), settings=sim.report(data))
    for key, series in data["runs"].items():
        data["runs"][key] = [[seed, *row] for seed, row in zip(sim.SEEDS, series, strict=True)]
    return {"streams_v2.json.gz": encode(data), "oversight_v2.json": encode(report)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--create", type=Path, help="create a new directory containing both v2 files")
    args = parser.parse_args()
    outputs = replay()
    if args.create:
        args.create.mkdir()
    for name, body in outputs.items():
        if args.create:
            with (args.create / name).open("xb") as f:
                f.write(gzip.compress(body, mtime=0) if name.endswith(".gz") else body)
        else:
            raw = (ROOT / name).read_bytes()
            if (gzip.decompress(raw) if name.endswith(".gz") else raw) != body:
                raise ValueError(name)
    print("Created" if args.create else "Verified", "36 settings on 96 paired histories.")


if __name__ == "__main__":
    main()
