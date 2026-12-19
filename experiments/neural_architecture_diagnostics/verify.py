"""Verify the retained teaching calculations or compare local CPU replays."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from math import isclose
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def load(path):
    return json.loads(path.read_bytes())


def counts(value):
    if isinstance(value, list):
        return [counts(row) for row in value]
    if isinstance(value, dict):
        return {k: counts(v) for k, v in value.items() if not k.endswith(("_seconds", "_ms"))}
    return value


def check_replay(original, replay, *, digits):
    require(replay["protocol_sha256"] == original["protocol_sha256"], "protocol changed")
    require(counts(replay["runs"]) == counts(original["runs"]), "run, seed, outcome or denominator changed")
    if digits:
        for field in ["train", "unused_validation", "split_sha256", "linear"]:
            require(replay[field] == original[field], f"digits {field} changed")
    else:
        for row in replay["runs"]:
            staged = row["arm"] == "journal-staged"
            elapsed = row["midpoint_evaluation_seconds"]
            require((elapsed > 0 if staged else elapsed == 0) and row["active_training_seconds"] > 0,
                    "invalid midpoint accounting")


def check_scale(original, replay):
    for key in ["sha256", "train", "compare", "split_seed"]:
        require(original[key] == replay[key], f"scale probe {key} changed")
    require(len(replay["runs"]) == 5, "expected five seed pairs")
    for a, b in zip(original["runs"], replay["runs"]):
        require((a["seed"], a["correct"]) == (b["seed"], b["correct"]), "scale probe seed or score changed")
        close = lambda x, y: isclose(x, y, rel_tol=1e-5, abs_tol=1e-7)
        require(close(a["factor"], b["factor"]), "scale factor changed")
        for level in ["high", "low"]:
            require(close(b["target_rms"]["trained_" + level], b["target_rms"]["random_" + level]),
                    "targets do not match within scale")
        for arm, values in a["gradient_norms"].items():
            grad = b["gradient_norms"][arm]
            require(close(a["target_rms"][arm], b["target_rms"][arm]), "target RMS changed")
            require(all(close(value, grad[k]) for k, value in values.items()), "gradient changed")
            require(close(grad["ratio"], grad["hidden"] / grad["labels"]), "gradient ratio changed")
    for arm, pct in original["mean_pct"].items():
        computed = mean(row["correct"][arm] for row in replay["runs"]) * 100 / replay["compare"]
        require(isclose(pct, computed) and isclose(pct, replay["mean_pct"][arm]), "scale mean changed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["journal", "digits", "scale"]:
        parser.add_argument("--" + name, type=Path)
    args = parser.parse_args()
    for name, digest in load(HERE / "teaching_inputs.json").items():
        require(sha256((HERE / name).read_bytes()).hexdigest() == digest, f"input changed: {name}")
    for path, local, arms in [
        (HERE, args.journal, ("journal-staged", "journal-interleaved", "indexed-interleaved")),
        (HERE / "digits", args.digits, ("guide", "direct", "logits", "hidden", "random-hidden")),
    ]:
        original = load(path / "results.json")
        protocol = load(path / "protocol.json")
        seeds = protocol["training"]["seeds"] if path == HERE else protocol["seeds"]
        require(Counter((r["seed"], r["arm"]) for r in original["runs"]) ==
                Counter((s, a) for s in seeds for a in arms), "missing or duplicate arm")
        require(original["protocol_sha256"] == sha256((path / "protocol.json").read_bytes()).hexdigest(),
                "retained protocol mismatch")
        if local:
            replay = load(local)
            check_replay(original, replay, digits=path != HERE)
            print(local, "counts match. PyTorch", replay["torch"], "retained", original["torch"])
        for arm in arms:
            rows = [r for r in original["runs"] if r["arm"] == arm]
            scores = [r["final"]["24/0"] if path == HERE else r for r in rows]
            key, n = ("exact", 2048) if path == HERE else ("correct", 270)
            print(arm, [r[key] for r in scores], "of", n, "mean %", round(100 * mean(r[key] for r in scores) / n, 1))
    print("linear", original["linear"]["correct"], "of", original["linear"]["test"])
    scale = load(HERE / "digits/scale_probe_results.json")
    check_scale(scale, load(args.scale) if args.scale else scale)
    print("Exploratory inner comparison, mean %", scale["mean_pct"])


if __name__ == "__main__":
    main()
